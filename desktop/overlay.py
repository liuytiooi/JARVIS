from __future__ import annotations

import tkinter as tk

from core.state import SystemState
from desktop.monitors import Monitor, list_monitors

WIDTH = 180
HEIGHT = 36
MARGIN = 24

# DOC-016 Design Language color philosophy (soft blue/cyan/amber/red), one
# entry per state actually reachable during a workflow run (DOC-003).
_STATE_LABELS: dict[SystemState, tuple[str, str]] = {
    SystemState.OFFLINE: ("● offline", "#666666"),
    SystemState.BOOTING: ("● booting", "#999999"),
    SystemState.INITIALIZING: ("● initializing", "#999999"),
    SystemState.READY: ("● ready", "#4a90d9"),
    SystemState.IDLE: ("● idle", "#4a90d9"),
    SystemState.LISTENING: ("● listening", "#50c878"),
    SystemState.UNDERSTANDING: ("● understanding", "#f5c542"),
    SystemState.PLANNING: ("● planning", "#f5c542"),
    SystemState.WORKING: ("● working", "#f5a623"),
    SystemState.RESPONDING: ("● responding", "#50c878"),
    SystemState.LEARNING: ("● learning", "#4a90d9"),
    SystemState.ERROR: ("● error", "#e74c3c"),
}


def state_label(state: SystemState) -> tuple[str, str]:
    return _STATE_LABELS.get(state, (f"● {state.value.lower()}", "#999999"))


def dock_position(
    monitors: list[Monitor], width: int = WIDTH, height: int = HEIGHT, margin: int = MARGIN
) -> tuple[int, int]:
    """DOC-018: one monitor -> collapsed corner of it (Single Monitor Mode).
    Two or more -> home on the secondary monitor (Multi Monitor Mode)."""
    target = monitors[1] if len(monitors) > 1 else monitors[0]
    x = target.right - width - margin
    y = target.bottom - height - margin
    return x, y


class Overlay:
    """The Desktop Presence window (DOC-011/DOC-018): a small, borderless,
    always-on-top label showing the Core Global State. It never decides its
    own state (v0.0.2 Global State principle) -- it only renders whatever
    `update_state()` is told."""

    def __init__(self, root: tk.Tk) -> None:
        self._root = root
        self._window = tk.Toplevel(root)
        self._window.overrideredirect(True)
        self._window.attributes("-topmost", True)
        try:
            self._window.attributes("-alpha", 0.85)
        except tk.TclError:
            pass
        self._window.configure(bg="#1e1e1e")

        self._label = tk.Label(
            self._window,
            text="",
            fg="#4a90d9",
            bg="#1e1e1e",
            font=("Segoe UI", 11),
        )
        self._label.pack(expand=True, fill="both", padx=12, pady=6)

        x, y = dock_position(list_monitors())
        self._window.geometry(f"{WIDTH}x{HEIGHT}+{x}+{y}")

    def update_state(self, state: SystemState) -> None:
        text, color = state_label(state)
        self._label.config(text=text, fg=color)
        self._root.update()

    def close(self) -> None:
        self._window.destroy()