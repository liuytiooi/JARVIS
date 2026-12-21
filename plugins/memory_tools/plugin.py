from __future__ import annotations

from typing import Any

from core.engine import Core
from memory import MemoryCategory, MemoryModule
from tools.base import Tool
from tools.manager import ToolManager


class RememberTool(Tool):
    name = "memory.remember"

    def __init__(self, memory: MemoryModule) -> None:
        self._memory = memory

    def execute(self, key: str, value: Any) -> str:
        self._memory.remember(MemoryCategory.SESSION, key, value)
        return f"remembered {key!r}"


class RecallTool(Tool):
    name = "memory.recall"

    def __init__(self, memory: MemoryModule) -> None:
        self._memory = memory

    def execute(self, key: str) -> Any:
        return self._memory.recall(MemoryCategory.SESSION, key)


def register(core: Core, tools: ToolManager) -> None:
    memory = core.get_module("memory")
    tools.register(RememberTool(memory))
    tools.register(RecallTool(memory))
