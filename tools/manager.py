from __future__ import annotations

from typing import Any

from core.engine import Core
from core.events import Event
from core.logger import get_logger
from tools.base import Tool

logger = get_logger("tools")


class ToolNotFound(Exception):
    """Raised when execute() is called with an unregistered tool name."""


class ToolManager:
    """DOC-007 Tool Manager (Layer 5, DOC-002). Registers Tools delivered by
    Plugins (DOC-015) and executes them by name.

    Publishes "ToolExecuted" itself (DOC-002's canonical event) -- it's the
    thing that actually executed the tool, so it's the thing that reports
    it, rather than a caller like WorkflowEngine faking it after the fact.
    """

    def __init__(self, core: Core) -> None:
        self._core = core
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        tool.initialize()
        self._tools[tool.name] = tool
        logger.system("Tool registered: %s", tool.name)

    def has(self, name: str) -> bool:
        return name in self._tools

    def execute(self, name: str, **kwargs: Any) -> Any:
        try:
            tool = self._tools[name]
        except KeyError as exc:
            raise ToolNotFound(f"Tool not registered: {name}") from exc

        if tool.required_permission is not None:
            self._core.get_service("permissions").require(tool.required_permission)

        tool.validate(**kwargs)
        result = tool.execute(**kwargs)

        self._core.publish(Event(type="ToolExecuted", source="tools", payload={"tool": name}))
        return result

    def shutdown(self) -> None:
        for tool in self._tools.values():
            tool.shutdown()
