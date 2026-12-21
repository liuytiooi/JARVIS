from __future__ import annotations

import ctypes
from ctypes import wintypes
from dataclasses import dataclass

user32 = ctypes.windll.user32

_ENUM_WINDOWS_PROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


@dataclass(frozen=True)
class WindowInfo:
    hwnd: int
    title: str


def list_windows() -> list[WindowInfo]:
    """Every currently visible, titled top-level window (DOC-018 Window
    Recognition / DOC-007 Desktop Tool Category: Window Manager)."""
    windows: list[WindowInfo] = []

    def _callback(hwnd: int, _lparam: int) -> bool:
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buffer = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buffer, length + 1)
                windows.append(WindowInfo(hwnd=hwnd, title=buffer.value))
        return True

    user32.EnumWindows(_ENUM_WINDOWS_PROC(_callback), 0)
    return windows


def get_active_window() -> WindowInfo | None:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None

    length = user32.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return WindowInfo(hwnd=hwnd, title=buffer.value)


def focus_window(hwnd: int) -> None:
    user32.SetForegroundWindow(hwnd)