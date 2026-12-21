import pytest

import vision.providers.opencv_camera as opencv_camera_module
from vision.camera import CameraUnavailable
from vision.providers.opencv_camera import OpenCvCameraProvider


class _FakeCapture:
    def __init__(self, opened: bool = True, frames: list | None = None) -> None:
        self._opened = opened
        self._frames = list(frames) if frames else []
        self.released = False

    def isOpened(self) -> bool:
        return self._opened

    def read(self):
        if self._frames:
            return True, self._frames.pop(0)
        return False, None

    def release(self) -> None:
        self.released = True


def test_raises_unavailable_when_camera_does_not_open():
    with pytest.raises(CameraUnavailable):
        OpenCvCameraProvider(capture_factory=lambda index: _FakeCapture(opened=False))


def test_capture_frame_returns_a_real_read_after_warmup():
    frames = ["warm1", "warm2", "warm3", "real"]
    fake = _FakeCapture(opened=True, frames=frames)

    provider = OpenCvCameraProvider(capture_factory=lambda index: fake, warmup_frames=3)

    assert provider.capture_frame() == "real"


def test_capture_frame_raises_unavailable_when_read_fails():
    fake = _FakeCapture(opened=True, frames=[])
    provider = OpenCvCameraProvider(capture_factory=lambda index: fake, warmup_frames=0)

    with pytest.raises(CameraUnavailable):
        provider.capture_frame()


def test_close_releases_the_capture():
    fake = _FakeCapture(opened=True, frames=["frame"])
    provider = OpenCvCameraProvider(capture_factory=lambda index: fake, warmup_frames=0)

    provider.close()

    assert fake.released is True


def test_device_name_resolves_via_find_camera_index(monkeypatch):
    monkeypatch.setattr(opencv_camera_module, "find_camera_index", lambda name: 3)
    received_index: list[int] = []

    def factory(index):
        received_index.append(index)
        return _FakeCapture(opened=True, frames=["frame"])

    OpenCvCameraProvider(device_name="Some Camera", capture_factory=factory, warmup_frames=0)

    assert received_index == [3]


def test_raises_unavailable_when_device_name_not_found(monkeypatch):
    monkeypatch.setattr(opencv_camera_module, "find_camera_index", lambda name: None)

    with pytest.raises(CameraUnavailable, match="No camera device matching"):
        OpenCvCameraProvider(
            device_name="Nonexistent", capture_factory=lambda index: _FakeCapture()
        )
