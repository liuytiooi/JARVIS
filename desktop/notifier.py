from __future__ import annotations

import tkinter as tk

from desktop.monitors import list_monitors
from desktop.overlay import HEIGHT as OVERLAY_HEIGHT
from desktop.overlay import MARGIN, WIDTH, dock_position

_NOTIFICATION_HEIGHT = 60
_GAP = 8


class Notifier:
    """DOC-011 Notification System: a small popup that appears and
    disappears on its own -- "Notifications should disappear automatically
    unless interaction is required." No interaction is supported here, so
    every notification auto-dismisses."""

    def __init__(self, root: tk.Tk) -> None:
        self._root = root

    def notify(self, title: str, message: str, duration_ms: int = 3000) -> None:
        overlay_x, overlay_y = dock_position(list_monitors(), WIDTH, OVERLAY_HEIGHT, MARGIN)

        popup = tk.Toplevel(self._root)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        try:
            popup.attributes("-alpha", 0.92)
        except tk.TclError:
            pass
        popup.configure(bg="#1e1e1e")

        tk.Label(
            popup, text=title, fg="#ffffff", bg="#1e1e1e", font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=12, pady=(8, 0))
        tk.Label(
            popup, text=message, fg="#cccccc", bg="#1e1e1e", font=("Segoe UI", 9), wraplength=WIDTH - 24
        ).pack(anchor="w", padx=12, pady=(0, 8))

        popup.geometry(
            f"{WIDTH}x{_NOTIFICATION_HEIGHT}+{overlay_x}+{overlay_y - _NOTIFICATION_HEIGHT - _GAP}"
        )

        self._root.update()
        popup.after(duration_ms, popup.destroy)