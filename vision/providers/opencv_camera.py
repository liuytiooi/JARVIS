from __future__ import annotations

from typing import Any, Callable

import cv2

from vision.camera import CameraUnavailable, Frame
from vision.devices import find_camera_index

_WARMUP_FRAMES = 5


def _default_capture_factory(index: int) -> Any:
    return cv2.VideoCapture(index, cv2.CAP_DSHOW)


class OpenCvCameraProvider:
    """MVP local CameraProvider (DOC-009) via OpenCV.

    `device_name` resolves to a specific index via vision.devices.
    find_camera_index (mirrors WindowsSapiSTT's device_name resolution in
    the Voice phase). `capture_factory` is injectable so tests can
    substitute a fake capture object instead of touching real hardware.
    """

    def __init__(
        self,
        device_name: str | None = None,
        device_index: int = 0,
        capture_factory: Callable[[int], Any] = _default_capture_factory,
        warmup_frames: int = _WARMUP_FRAMES,
    ) -> None:
        index = device_index
        if device_name is not None:
            found = find_camera_index(device_name)
            if found is None:
                raise CameraUnavailable(f"No camera device matching {device_name!r} was found.")
            index = found

        self._capture = capture_factory(index)
        if not self._capture.isOpened():
            raise CameraUnavailable(f"Could not open camera at index {index}.")

        # The first frame or two from many webcams is solid black while the
        # sensor warms up -- confirmed on this machine. Discard a few before
        # considering the camera ready.
        for _ in range(warmup_frames):
            self._capture.read()

    def capture_frame(self) -> Frame:
        ok, frame = self._capture.read()
        if not ok:
            raise CameraUnavailable("Camera did not return a frame.")
        return frame

    def close(self) -> None:
        self._capture.release()