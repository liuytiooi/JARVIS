from __future__ import annotations

import tkinter as tk

from core.engine import Core
from core.events import Event
from core.logger import get_logger
from core.state import SystemState
from desktop.notifier import Notifier
from desktop.overlay import Overlay
from desktop.windows import WindowInfo, focus_window, get_active_window, list_windows

logger = get_logger("desktop")


class DesktopModule:
    """DOC-018 Desktop (the Environment JARVIS sits in -- see "Desktop =
    Environment, Orb = Entity"). Owns the one Tk root for this process;
    Overlay and Notifier are Toplevels off of it.

    Subscribes to "StateChanged" so the overlay repaints on every Core
    Global State transition -- the first time that state becomes visible
    instead of only printed to console.

    Accepts an optional externally-owned `root` (only used by tests, which
    share a single Tk interpreter across cases -- creating and destroying
    several `tk.Tk()` roots within one process is unreliable on some Tcl/Tk
    builds). `main.py` never passes one, so the real app still creates
    exactly one root, as it always did.
    """

    def __init__(self, core: Core, root: tk.Tk | None = None) -> None:
        self._core = core
        self._owns_root = root is None
        self._root = root or tk.Tk()
        if self._owns_root:
            self._root.withdraw()  # hide the default blank Tk window

        self.overlay = Overlay(self._root)
        self.notifier = Notifier(self._root)
        self.overlay.update_state(core.state)

        core.subscribe("StateChanged", self._on_state_changed)
        logger.system("Desktop presence started")

    def _on_state_changed(self, event: Event) -> None:
        self.overlay.update_state(SystemState(event.payload["current"]))

    def list_windows(self) -> list[WindowInfo]:
        return list_windows()

    def get_active_window(self) -> WindowInfo | None:
        return get_active_window()

    def focus_window(self, hwnd: int) -> None:
        focus_window(hwnd)

    def notify(self, title: str, message: str, duration_ms: int = 3000) -> None:
        self.notifier.notify(title, message, duration_ms)

    def process_events(self) -> None:
        """Run pending Tk work from the thread that owns the desktop UI.

        The CLI waits for stdin on a worker thread, while the main thread
        repeatedly calls this method. This keeps the overlay and timed
        notifications responsive even when the user has not typed a command.
        """
        self._root.update_idletasks()
        self._root.update()

    def shutdown(self) -> None:
        self._core.unsubscribe("StateChanged", self._on_state_changed)
        self.overlay.close()
        if self._owns_root:
            self._root.destroy()
