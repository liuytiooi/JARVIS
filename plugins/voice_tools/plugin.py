from __future__ import annotations

from core.engine import Core
from tools.base import Tool
from tools.manager import ToolManager
from voice import VoiceModule


class SpeakTool(Tool):
    name = "voice.speak"

    def __init__(self, voice: VoiceModule) -> None:
        self._voice = voice

    def execute(self, text: str) -> str:
        self._voice.speak(text)
        return f"spoke: {text}"


def register(core: Core, tools: ToolManager) -> None:
    voice = core.get_module("voice")
    tools.register(SpeakTool(voice))