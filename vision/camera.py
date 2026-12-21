from __future__ import annotations

from typing import Any, Protocol

# A captured frame -- an ndarray in practice (BGR, as OpenCV returns), but
# typed loosely here so this interface doesn't force numpy on anything that
# only imports the Protocol.
Frame = Any


class CameraProvider(Protocol):
    """DOC-009 Camera Vision, behind an interface -- same discipline as
    voice/stt.py's STTProvider. Nothing outside vision/providers/ ever
    imports OpenCV directly."""

    def capture_frame(self) -> Frame: ...


class CameraUnavailable(Exception):
    """The provider itself can't be used at all (e.g. no camera device, or
    the requested device name doesn't match anything)."""


class NullCameraProvider:
    """Safe fallback when no real camera provider could be initialized.
    Always fails the same well-defined way."""

    def capture_frame(self) -> Frame:
        raise CameraUnavailable("No camera provider is available.")