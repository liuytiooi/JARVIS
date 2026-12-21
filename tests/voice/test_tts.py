import pywintypes
import pytest
from threading import Event, Thread

from voice.providers.sapi import WindowsSapiTTS
from voice.tts import TTSUnavailable


class _FakeVoice:
    def __init__(self) -> None:
        self.spoken: list[str] = []

    def Speak(self, text: str, flags: int = 0) -> None:
        self.spoken.append(text)

    def WaitUntilDone(self, timeout_ms: int) -> bool:
        return True


def test_speak_delegates_to_the_underlying_voice():
    fake_voice = _FakeVoice()
    tts = WindowsSapiTTS(voice_factory=lambda device_name: fake_voice)

    tts.speak("hello")

    assert fake_voice.spoken == ["hello"]


def test_interrupt_signal_is_sent_without_calling_com_from_another_thread():
    class _InterruptibleVoice(_FakeVoice):
        def __init__(self) -> None:
            super().__init__()
            self.started = Event()
            self.purged = Event()

        def WaitUntilDone(self, timeout_ms: int) -> bool:
            return self.purged.is_set()

        def Speak(self, text: str, flags: int = 0) -> None:
            super().Speak(text, flags)
            if flags == 1:
                self.started.set()
            elif flags == 2:
                self.purged.set()

    fake_voice = _InterruptibleVoice()
    tts = WindowsSapiTTS(voice_factory=lambda device_name: fake_voice)

    speaker = Thread(target=tts.speak, args=("hello",))
    speaker.start()
    assert fake_voice.started.wait(timeout=1.0)
    tts.interrupt()
    speaker.join(timeout=1.0)

    assert not speaker.is_alive()
    assert fake_voice.spoken == ["hello", ""]


def test_raises_unavailable_when_factory_fails():
    def failing_factory(device_name):
        raise pywintypes.com_error(-2147024809, "invalid voice", None, None)

    with pytest.raises(TTSUnavailable):
        WindowsSapiTTS(voice_factory=failing_factory)


def test_device_name_is_forwarded_to_the_voice_factory():
    received: list[str | None] = []

    def factory(device_name):
        received.append(device_name)
        return _FakeVoice()

    WindowsSapiTTS(device_name="Webcam Speaker", voice_factory=factory)

    assert received == ["Webcam Speaker"]


def test_real_default_factory_raises_unavailable_for_unknown_device_name():
    """Uses the real SAPI output-device enumeration (safe, and confirmed
    working: this machine has 2 real output devices), with a name
    guaranteed not to match any of them."""
    with pytest.raises(TTSUnavailable, match="No audio output device matching"):
        WindowsSapiTTS(device_name="Definitely Not A Real Device XYZ123")
