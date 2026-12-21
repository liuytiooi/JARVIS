from __future__ import annotations

import ctypes
from ctypes import wintypes

from PIL import Image, ImageGrab

user32 = ctypes.windll.user32


def capture_screen() -> Image.Image:
    """DOC-009 Screen Understanding groundwork -- just the raw pixels.
    Confirmed working for real on this machine (captures the actual
    interactive desktop). OCR on top of this is deferred -- no Tesseract
    engine installed yet, and Windows' own OCR API has no Python 3.14
    wheel yet either."""
    return ImageGrab.grab()


def cursor_position() -> tuple[int, int]:
    """DOC-009 Cursor Tracking. Stdlib ctypes, same style as
    desktop/windows.py -- no new dependency needed for this one."""
    point = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(point))
    return (point.x, point.y)