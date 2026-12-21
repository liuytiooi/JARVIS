from desktop.module import DesktopModule
from desktop.monitors import Monitor, list_monitors
from desktop.overlay import dock_position, state_label
from desktop.windows import WindowInfo, focus_window, get_active_window, list_windows

__all__ = [
    "DesktopModule",
    "Monitor",
    "list_monitors",
    "dock_position",
    "state_label",
    "WindowInfo",
    "focus_window",
    "get_active_window",
    "list_windows",
]