from core import Core
from voice import VoiceModule


class _FakeSTT:
    def __init__(self, text: str = "hi") -> None:
        self.text = text
        self.calls: list[float] = []

    def listen(self, timeout: float = 10.0) -> str:
        self.calls.append(timeout)
        return self.text


class _FakeTTS:
    def __init__(self) -> None:
        self.spoken: list[str] = []

    def speak(self, text: str) -> None:
        self.spoken.append(text)


def _make_core(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()
    return core


def test_listen_delegates_to_the_stt_provider(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    stt = _FakeSTT(text="hello jarvis")
    voice = VoiceModule(core, stt=stt, tts=_FakeTTS())

    try:
        assert voice.listen(timeout=5.0) == "hello jarvis"
        assert stt.calls == [5.0]
    finally:
        core.shutdown()


def test_speak_delegates_to_the_tts_provider(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    tts = _FakeTTS()
    voice = VoiceModule(core, stt=_FakeSTT(), tts=tts)

    try:
        voice.speak("hello")

        assert tts.spoken == ["hello"]
    finally:
        core.shutdown()


def test_registered_as_a_core_module(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    voice = VoiceModule(core, stt=_FakeSTT(), tts=_FakeTTS())
    core.register_module("voice", voice)

    try:
        assert core.get_module("voice") is voice
    finally:
        core.shutdown()
