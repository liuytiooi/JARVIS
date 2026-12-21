from threading import Event

from vision.gestures import CameraGestureSession
from vision.gestures import HandPointerController, HandPose


class _FakePointer:
    def __init__(self) -> None:
        self.moves: list[tuple[int, int]] = []
        self.downs = 0
        self.ups = 0

    def move(self, x: int, y: int) -> None:
        self.moves.append((x, y))

    def press_left(self) -> None:
        self.downs += 1

    def release_left(self) -> None:
        self.ups += 1


def test_hand_position_maps_to_virtual_desktop_coordinates():
    pointer = _FakePointer()
    controller = HandPointerController(
        pointer,
        screen_bounds=(-1920, 0, 3840, 1080),
        smoothing=1.0,
    )

    controller.process(HandPose(x=0.75, y=0.5, pinch_distance=0.2))

    assert pointer.moves == [(959, 540)]


def test_pinch_hysteresis_emits_one_grab_and_one_drop():
    pointer = _FakePointer()
    controller = HandPointerController(pointer, (0, 0, 1920, 1080), smoothing=1.0)

    assert controller.process(HandPose(0.5, 0.5, 0.04)) == "grab"
    assert controller.process(HandPose(0.51, 0.5, 0.05)) == "move"
    assert controller.process(HandPose(0.52, 0.5, 0.08)) == "drop"
    assert (pointer.downs, pointer.ups) == (1, 1)


def test_losing_hand_or_stopping_releases_an_active_drag():
    pointer = _FakePointer()
    controller = HandPointerController(pointer, (0, 0, 100, 100), smoothing=1.0)

    controller.process(HandPose(0.5, 0.5, 0.03))
    assert controller.process(None) == "drop"
    controller.process(HandPose(0.5, 0.5, 0.03))
    controller.stop()

    assert (pointer.downs, pointer.ups) == (2, 2)


def test_camera_session_feeds_frames_to_tracker_and_stops_cleanly():
    class _Camera:
        def capture_frame(self):
            return "synthetic-frame"

    class _Tracker:
        def __init__(self) -> None:
            self.called = Event()

        def detect(self, frame):
            assert frame == "synthetic-frame"
            self.called.set()
            return None

    pointer = _FakePointer()
    tracker = _Tracker()
    controller = HandPointerController(pointer, (0, 0, 100, 100))
    session = CameraGestureSession(_Camera(), tracker, controller, frames_per_second=60)

    session.start()
    try:
        assert tracker.called.wait(timeout=1.0)
        assert session.running
    finally:
        session.stop(timeout=1.0)

    assert not session.running
    assert session.error is None
