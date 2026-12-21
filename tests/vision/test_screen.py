from vision.screen import capture_screen, cursor_position


def test_capture_screen_returns_a_real_image():
    image = capture_screen()

    assert image.size[0] > 0
    assert image.size[1] > 0


def test_cursor_position_returns_int_tuple():
    x, y = cursor_position()

    assert isinstance(x, int)
    assert isinstance(y, int)
