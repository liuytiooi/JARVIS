from __future__ import annotations

from typing import Protocol


class TTSProvider(Protocol):
    """DOC-010 Speech Synthesis, behind the same kind of interface as
    STTProvider -- the Voice module never talks to a concrete engine."""

    def speak(self, text: str) -> None: ...

    def interrupt(self) -> None: ...


class TTSUnavailable(Exception):
    """The provider itself can't be used at all (e.g. the synthesis engine
    failed to initialize)."""
