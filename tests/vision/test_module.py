from core import Core
from vision import VisionModule


class _FakeCamera:
    def __init__(self, frame=None) -> None:
        self.frame = frame if frame is not None else "frame"
        self.calls = 0
        self.closed = False

    def capture_frame(self):
        self.calls += 1
        return self.frame

    def close(self) -> None:
        self.closed = True


def _make_core(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()
    return core


def test_capture_frame_delegates_to_camera_provider(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    camera = _FakeCamera(frame="hello-frame")
    vision = VisionModule(core, camera=camera)

    try:
        assert vision.capture_frame() == "hello-frame"
        assert camera.calls == 1
    finally:
        core.shutdown()


def test_capture_screen_and_cursor_position_work_without_touching_the_camera(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    camera = _FakeCamera()
    vision = VisionModule(core, camera=camera)

    try:
        image = vision.capture_screen()
        assert image.size[0] > 0

        x, y = vision.cursor_position()
        assert isinstance(x, int)
        assert isinstance(y, int)

        assert camera.calls == 0
    finally:
        core.shutdown()


def test_registered_as_a_core_module(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    vision = VisionModule(core, camera=_FakeCamera())
    core.register_module("vision", vision)

    try:
        assert core.get_module("vision") is vision
    finally:
        core.shutdown()


def test_close_delegates_to_camera_provider(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    camera = _FakeCamera()
    vision = VisionModule(core, camera=camera)

    try:
        vision.close()
        assert camera.closed
    finally:
        core.shutdown()
