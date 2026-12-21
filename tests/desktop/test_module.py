import logging
from unittest.mock import Mock

from core import Core, SystemState
from desktop import DesktopModule
from desktop.overlay import state_label


def _make_core(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()
    return core


def test_construction_paints_the_current_state(tmp_path, monkeypatch, shared_tk_root):
    core = _make_core(tmp_path, monkeypatch)
    desktop = DesktopModule(core, root=shared_tk_root)

    try:
        text, color = state_label(core.state)
        assert desktop.overlay._label.cget("text") == text
        assert desktop.overlay._label.cget("fg") == color
    finally:
        desktop.shutdown()
        core.shutdown()


def test_core_state_change_repaints_the_overlay(tmp_path, monkeypatch, shared_tk_root):
    core = _make_core(tmp_path, monkeypatch)
    desktop = DesktopModule(core, root=shared_tk_root)

    try:
        core.set_state(SystemState.WORKING)

        text, color = state_label(SystemState.WORKING)
        assert desktop.overlay._label.cget("text") == text
        assert desktop.overlay._label.cget("fg") == color
    finally:
        desktop.shutdown()
        core.shutdown()


def test_registered_as_a_core_module(tmp_path, monkeypatch, shared_tk_root):
    core = _make_core(tmp_path, monkeypatch)
    desktop = DesktopModule(core, root=shared_tk_root)
    core.register_module("desktop", desktop)

    try:
        assert core.get_module("desktop") is desktop
    finally:
        desktop.shutdown()
        core.shutdown()


def test_notify_does_not_raise(tmp_path, monkeypatch, shared_tk_root):
    core = _make_core(tmp_path, monkeypatch)
    desktop = DesktopModule(core, root=shared_tk_root)

    try:
        desktop.notify("Title", "Message", duration_ms=50)
    finally:
        desktop.shutdown()
        core.shutdown()


def test_process_events_pumps_the_tk_root(tmp_path, monkeypatch, shared_tk_root):
    core = _make_core(tmp_path, monkeypatch)
    desktop = DesktopModule(core, root=shared_tk_root)
    update_idletasks = Mock()
    update = Mock()
    monkeypatch.setattr(shared_tk_root, "update_idletasks", update_idletasks)
    monkeypatch.setattr(shared_tk_root, "update", update)

    try:
        desktop.process_events()

        update_idletasks.assert_called_once_with()
        update.assert_called_once_with()
    finally:
        desktop.shutdown()
        core.shutdown()


def test_shutdown_unsubscribes_before_core_shutdown_state_change(
    tmp_path, monkeypatch, shared_tk_root, caplog
):
    """Regression test: core.shutdown() transitions to OFFLINE and publishes
    one more StateChanged. If DesktopModule were still subscribed, its
    handler would try to repaint a Toplevel that desktop.shutdown() already
    destroyed -- EventBus swallows the resulting TclError (so nothing here
    would otherwise fail), but it must not be logged as an error at all."""
    core = _make_core(tmp_path, monkeypatch)
    desktop = DesktopModule(core, root=shared_tk_root)
    core.set_state(SystemState.WORKING)  # anything other than OFFLINE

    with caplog.at_level(logging.ERROR, logger="jarvis"):
        desktop.shutdown()
        core.shutdown()

    assert not any(record.levelno >= logging.ERROR for record in caplog.records)
