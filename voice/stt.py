from __future__ import annotations

from typing import Protocol


class STTProvider(Protocol):
    """DOC-010 Speech Recognition, behind an interface (per explicit
    instruction): the Voice module depends only on this, never on a
    concrete provider. Whisper API / faster-whisper / anything else can be
    added later as another implementation of this same Protocol.
    """

    def listen(self, timeout: float = 10.0) -> str: ...


class STTUnavailable(Exception):
    """The provider itself can't be used at all (e.g. the OS denied
    microphone access, or the required backend isn't installed)."""


class STTTimeout(Exception):
    """The provider is usable, but nothing was recognized within the
    timeout."""


class STTCancelled(Exception):
    """The active recognition request was cancelled by its caller."""


class NullSTTProvider:
    """Safe fallback when no real STT provider could be initialized.
    Always fails the same well-defined way, so callers (main.py, tests)
    handle "no STT available" identically regardless of why."""

    def listen(self, timeout: float = 10.0) -> str:
        raise STTUnavailable("No speech-to-text provider is available.")
