from desktop.monitors import Monitor, list_monitors


def test_list_monitors_returns_at_least_one_real_monitor():
    monitors = list_monitors()

    assert len(monitors) >= 1
    for monitor in monitors:
        assert isinstance(monitor, Monitor)
        assert monitor.right > monitor.left
        assert monitor.bottom > monitor.top
        assert monitor.width == monitor.right - monitor.left
        assert monitor.height == monitor.bottom - monitor.top
