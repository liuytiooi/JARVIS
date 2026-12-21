import threading
import time

import pywintypes
import pytest

from voice.providers.sapi import WindowsSapiSTT
from voice.stt import NullSTTProvider, STTCancelled, STTTimeout, STTUnavailable


class _FakeContext:
    def __init__(self) -> None:
        self.recognized_text = None


def test_raises_unavailable_when_factory_fails():
    """Mirrors the real, currently-reproducible failure on this machine:
    SAPI.SpInprocRecognizer -> CreateRecoContext() raising a com_error
    because the OS denies microphone access."""

    def failing_factory(device_name):
        raise pywintypes.com_error(-2147024891, "Access is denied.", None, None)

    with pytest.raises(STTUnavailable):
        WindowsSapiSTT(context_factory=failing_factory)


def test_listen_returns_text_once_recognition_event_fires():
    fake_context = _FakeContext()
    stt = WindowsSapiSTT(context_factory=lambda device_name: fake_context)

    def _fire_recognition():
        time.sleep(0.1)
        fake_context.recognized_text = "hello jarvis"  # simulates OnRecognition

    threading.Thread(target=_fire_recognition, daemon=True).start()

    assert stt.listen(timeout=2.0) == "hello jarvis"


def test_listen_times_out_when_nothing_recognized():
    stt = WindowsSapiSTT(context_factory=lambda device_name: _FakeContext())

    with pytest.raises(STTTimeout):
        stt.listen(timeout=0.2)


def test_listen_can_be_cancelled_without_cross_thread_com_calls():
    stt = WindowsSapiSTT(context_factory=lambda device_name: _FakeContext())
    stt.cancel()

    with pytest.raises(STTCancelled):
        stt.listen(timeout=2.0)


def test_device_name_is_forwarded_to_the_context_factory():
    received: list[str | None] = []

    def factory(device_name):
        received.append(device_name)
        return _FakeContext()

    WindowsSapiSTT(device_name="Webcam Mic", context_factory=factory)

    assert received == ["Webcam Mic"]


def test_null_stt_provider_always_raises_unavailable():
    with pytest.raises(STTUnavailable):
        NullSTTProvider().listen()


def test_real_default_factory_raises_unavailable_for_unknown_device_name():
    """Uses the real SAPI device enumeration (safe -- it never actually
    captures audio), with a name guaranteed not to match any real device."""
    with pytest.raises(STTUnavailable, match="No audio input device matching"):
        WindowsSapiSTT(device_name="Definitely Not A Real Device XYZ123")
