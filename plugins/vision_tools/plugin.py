from __future__ import annotations

from core.engine import Core
from tools.base import Tool
from tools.manager import ToolManager
from vision import VisionModule


class CursorTool(Tool):
    name = "vision.cursor"

    def __init__(self, vision: VisionModule) -> None:
        self._vision = vision

    def execute(self) -> str:
        x, y = self._vision.cursor_position()
        return f"cursor at ({x}, {y})"


class CameraCaptureTool(Tool):
    name = "vision.camera.capture"

    def __init__(self, vision: VisionModule) -> None:
        self._vision = vision

    def execute(self) -> str:
        frame = self._vision.capture_frame()
        shape = getattr(frame, "shape", None)
        if shape is None or len(shape) < 2:
            return "camera frame captured"
        height, width = shape[:2]
        return f"camera frame captured ({width}x{height})"


def register(core: Core, tools: ToolManager) -> None:
    vision = core.get_module("vision")
    tools.register(CursorTool(vision))
    tools.register(CameraCaptureTool(vision))
