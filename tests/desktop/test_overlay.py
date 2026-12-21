from core.state import SystemState
from desktop.monitors import Monitor
from desktop.overlay import HEIGHT, WIDTH, Overlay, dock_position, state_label

_REACHABLE_STATES = [
    SystemState.IDLE,
    SystemState.LISTENING,
    SystemState.UNDERSTANDING,
    SystemState.PLANNING,
    SystemState.WORKING,
    SystemState.RESPONDING,
    SystemState.ERROR,
]


def test_state_label_covers_every_reachable_state_with_a_non_empty_label():
    for state in _REACHABLE_STATES:
        text, color = state_label(state)
        assert text
        assert color.startswith("#")


def test_state_label_gives_error_and_idle_distinct_colors():
    _, idle_color = state_label(SystemState.IDLE)
    _, error_color = state_label(SystemState.ERROR)

    assert idle_color != error_color


def test_dock_position_single_monitor_uses_its_bottom_right_corner():
    monitor = Monitor(left=0, top=0, right=1920, bottom=1080)

    x, y = dock_position([monitor], width=100, height=50, margin=10)

    assert x == 1920 - 100 - 10
    assert y == 1080 - 50 - 10


def test_dock_position_two_monitors_homes_on_the_second():
    primary = Monitor(left=0, top=0, right=1920, bottom=1080)
    secondary = Monitor(left=1920, top=0, right=3840, bottom=1080)

    x, y = dock_position([primary, secondary], width=100, height=50, margin=10)

    assert x == 3840 - 100 - 10
    assert y == 1080 - 50 - 10


def test_overlay_widget_reflects_update_state(shared_tk_root):
    overlay = Overlay(shared_tk_root)

    try:
        overlay.update_state(SystemState.WORKING)

        text, color = state_label(SystemState.WORKING)
        assert overlay._label.cget("text") == text
        assert overlay._label.cget("fg") == color
    finally:
        overlay.close()


def test_overlay_geometry_matches_dock_position(shared_tk_root):
    overlay = Overlay(shared_tk_root)

    try:
        shared_tk_root.update_idletasks()
        geometry = overlay._window.geometry()
        assert f"{WIDTH}x{HEIGHT}" in geometry
    finally:
        overlay.close()
