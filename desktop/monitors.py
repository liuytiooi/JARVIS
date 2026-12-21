from __future__ import annotations

import ctypes
from ctypes import wintypes
from dataclasses import dataclass

user32 = ctypes.windll.user32

_MONITOR_ENUM_PROC = ctypes.WINFUNCTYPE(
    wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM
)


@dataclass(frozen=True)
class Monitor:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        return self.right - self.left

    @property
    def height(self) -> int:
        return self.bottom - self.top


def list_monitors() -> list[Monitor]:
    """Every connected monitor (DOC-018 Multi Monitor Mode / Single Monitor
    Mode). Always returns at least one -- a real desktop always has a
    primary display."""
    monitors: list[Monitor] = []

    def _callback(_hmonitor: int, _hdc: int, rect_ptr, _lparam: int) -> bool:
        rect = rect_ptr.contents
        monitors.append(Monitor(left=rect.left, top=rect.top, right=rect.right, bottom=rect.bottom))
        return True

    user32.EnumDisplayMonitors(0, 0, _MONITOR_ENUM_PROC(_callback), 0)
    return monitors