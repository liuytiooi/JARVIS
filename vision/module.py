from __future__ import annotations

from PIL import Image

from core.engine import Core
from core.logger import get_logger
from vision.camera import CameraProvider, Frame
from vision.devices import CameraDevice, list_camera_devices
from vision.screen import capture_screen, cursor_position

logger = get_logger("vision")


class VisionModule:
    """DOC-009 Vision System, registered into Core's Module Registry
    (DOC-003). Depends only on the CameraProvider interface -- never a
    concrete engine -- so the MVP local OpenCV provider can be swapped
    later without touching this class (same discipline as Voice's
    STTProvider).

    capture_screen()/cursor_position() don't need a camera at all and
    always work; capture_frame() goes through whichever CameraProvider was
    injected. Face/object detection is deferred (DOC-009 Future Ideas) --
    OpenCV 5.x dropped the bundled Haar cascade in favor of a DNN model
    that needs a separate download, the same category of extra setup as
    the OCR engine binary, and was deferred for the same reason.
    """

    def __init__(self, core: Core, camera: CameraProvider) -> None:
        self._core = core
        self._camera = camera
        logger.system("Vision module started")

    def capture_frame(self) -> Frame:
        return self._camera.capture_frame()

    def capture_screen(self) -> Image.Image:
        return capture_screen()

    def cursor_position(self) -> tuple[int, int]:
        return cursor_position()

    def list_camera_devices(self) -> list[CameraDevice]:
        return list_camera_devices()

    def close(self) -> None:
        close = getattr(self._camera, "close", None)
        if callable(close):
            close()
