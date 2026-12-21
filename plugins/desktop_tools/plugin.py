from __future__ import annotations

from core.engine import Core
from desktop import DesktopModule
from tools.base import Tool
from tools.manager import ToolManager


class NotifyTool(Tool):
    name = "desktop.notify"

    def __init__(self, desktop: DesktopModule) -> None:
        self._desktop = desktop

    def execute(self, title: str, message: str) -> str:
        self._desktop.notify(title, message)
        return f"notified: {title}"


def register(core: Core, tools: ToolManager) -> None:
    desktop = core.get_module("desktop")
    tools.register(NotifyTool(desktop))