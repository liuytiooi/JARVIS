from __future__ import annotations

from core.engine import Core
from core.logger import get_logger
from voice.devices import AudioDevice, list_input_devices, list_output_devices
from voice.stt import STTProvider
from voice.tts import TTSProvider

logger = get_logger("voice")


class VoiceModule:
    """DOC-010 Voice System, registered into Core's Module Registry
    (DOC-003). Depends only on the STTProvider/TTSProvider interfaces --
    never a concrete engine -- so the MVP local provider can be swapped
    for Whisper API, faster-whisper, or anything else later without
    touching this class.
    """

    def __init__(self, core: Core, stt: STTProvider, tts: TTSProvider) -> None:
        self._core = core
        self._stt = stt
        self._tts = tts
        logger.system("Voice module started")

    def listen(self, timeout: float = 10.0) -> str:
        return self._stt.listen(timeout=timeout)

    def speak(self, text: str) -> None:
        self._tts.speak(text)

    def interrupt(self) -> None:
        interrupt = getattr(self._tts, "interrupt", None)
        if callable(interrupt):
            interrupt()

    def list_input_devices(self) -> list[AudioDevice]:
        return list_input_devices()

    def list_output_devices(self) -> list[AudioDevice]:
        return list_output_devices()
