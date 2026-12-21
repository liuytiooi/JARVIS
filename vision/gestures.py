from __future__ import annotations

import ctypes
import time
from dataclasses import dataclass
from threading import Event, Thread, current_thread
from typing import Protocol

from vision.camera import CameraProvider


@dataclass(frozen=True)
class HandPose:
    """Normalized hand center and normalized thumb/index distance."""

    x: float
    y: float
    pinch_distance: float


class HandTracker(Protocol):
    """Pluggable hand landmark detector; concrete model remains hardware-ready."""

    def detect(self, frame: object) -> HandPose | None: ...


class PointerBackend(Protocol):
    def move(self, x: int, y: int) -> None: ...

    def press_left(self) -> None: ...

    def release_left(self) -> None: ...


class WindowsPointerBackend:
    """Virtual-desktop mouse actions through the Windows user32 API."""

    _LEFT_DOWN = 0x0002
    _LEFT_UP = 0x0004

    def __init__(self) -> None:
        if not hasattr(ctypes, "windll"):
            raise OSError("Windows pointer control is only available on Windows.")
        self._user32 = ctypes.windll.user32

    def move(self, x: int, y: int) -> None:
        if not self._user32.SetCursorPos(x, y):
            raise ctypes.WinError(ctypes.get_last_error())

    def press_left(self) -> None:
        self._user32.mouse_event(self._LEFT_DOWN, 0, 0, 0, 0)

    def release_left(self) -> None:
        self._user32.mouse_event(self._LEFT_UP, 0, 0, 0, 0)


class HandPointerController:
    """Map hand position to a cursor and pinch transitions to grab/release."""

    def __init__(
        self,
        pointer: PointerBackend,
        screen_bounds: tuple[int, int, int, int],
        *,
        pinch_start: float = 0.045,
        pinch_release: float = 0.07,
        smoothing: float = 0.35,
    ) -> None:
        left, top, width, height = screen_bounds
        if width <= 0 or height <= 0:
            raise ValueError("screen dimensions must be positive")
        if not 0 < pinch_start < pinch_release:
            raise ValueError("pinch thresholds are invalid")
        if not 0 < smoothing <= 1:
            raise ValueError("smoothing must be in (0, 1]")
        self._pointer = pointer
        self._left, self._top = left, top
        self._width, self._height = width, height
        self._pinch_start = pinch_start
        self._pinch_release = pinch_release
        self._smoothing = smoothing
        self._position: tuple[float, float] | None = None
        self._pinching = False

    @property
    def pinching(self) -> bool:
        return self._pinching

    def process(self, pose: HandPose | None) -> str:
        if pose is None:
            self._position = None
            if self._pinching:
                self._pointer.release_left()
                self._pinching = False
                return "drop"
            return "no_hand"

        x = min(1.0, max(0.0, pose.x))
        y = min(1.0, max(0.0, pose.y))
        if self._position is None:
            self._position = (x, y)
        else:
            old_x, old_y = self._position
            self._position = (
                old_x + (x - old_x) * self._smoothing,
                old_y + (y - old_y) * self._smoothing,
            )
        smooth_x, smooth_y = self._position
        screen_x = self._left + round(smooth_x * (self._width - 1))
        screen_y = self._top + round(smooth_y * (self._height - 1))
        self._pointer.move(screen_x, screen_y)

        if not self._pinching and pose.pinch_distance <= self._pinch_start:
            self._pointer.press_left()
            self._pinching = True
            return "grab"
        if self._pinching and pose.pinch_distance >= self._pinch_release:
            self._pointer.release_left()
            self._pinching = False
            return "drop"
        return "move"

    def stop(self) -> None:
        if self._pinching:
            self._pointer.release_left()
            self._pinching = False


class CameraGestureSession:
    """Run camera frames through an injected hand tracker and pointer controller."""

    def __init__(
        self,
        camera: CameraProvider,
        tracker: HandTracker,
        controller: HandPointerController,
        *,
        frames_per_second: float = 30.0,
    ) -> None:
        if frames_per_second <= 0:
            raise ValueError("frames_per_second must be positive")
        self._camera = camera
        self._tracker = tracker
        self._controller = controller
        self._frame_interval = 1.0 / frames_per_second
        self._stop = Event()
        self._thread: Thread | None = None
        self._error: Exception | None = None

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    @property
    def error(self) -> Exception | None:
        return self._error

    def start(self) -> None:
        if self.running:
            return
        self._error = None
        self._stop.clear()
        self._thread = Thread(target=self._run, name="jarvis-camera-gestures", daemon=True)
        self._thread.start()

    def stop(self, timeout: float | None = None) -> None:
        self._stop.set()
        if self._thread is not None and self._thread is not current_thread():
            self._thread.join(timeout)
        self._controller.stop()

    def _run(self) -> None:
        try:
            while not self._stop.is_set():
                frame_started = time.monotonic()
                frame = self._camera.capture_frame()
                pose = self._tracker.detect(frame)
                self._controller.process(pose)
                elapsed = time.monotonic() - frame_started
                self._stop.wait(max(0.0, self._frame_interval - elapsed))
        except Exception as exc:
            self._error = exc
            self._stop.set()
        finally:
            self._controller.stop()
