from desktop.windows import WindowInfo, get_active_window, list_windows


def test_list_windows_returns_window_info_list():
    windows = list_windows()

    assert isinstance(windows, list)
    for window in windows:
        assert isinstance(window, WindowInfo)
        assert isinstance(window.hwnd, int)
        assert isinstance(window.title, str)
        assert window.title  # only titled windows are included


def test_get_active_window_returns_window_info_or_none():
    active = get_active_window()

    assert active is None or isinstance(active, WindowInfo)
