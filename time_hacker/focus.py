from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from time import monotonic
from typing import Callable
from uuid import uuid4


@dataclass(frozen=True)
class FocusSession:
    id: str
    goal: str
    started_at: datetime
    ends_at: datetime
    duration_seconds: float


class FocusSessionManager:
    """User-controlled, in-memory focus countdown with no app restrictions."""

    def __init__(self, clock: Callable[[], float] = monotonic) -> None:
        self._clock = clock
        self._session: FocusSession | None = None
        self._deadline: float | None = None

    @property
    def active(self) -> FocusSession | None:
        return self._session

    def seconds_remaining(self) -> int | None:
        if self._deadline is None:
            return None
        return max(0, int(self._deadline - self._clock() + 0.999))

    def start(self, duration_seconds: float, goal: str = "") -> FocusSession:
        if self._session is not None:
            raise ValueError("a focus session is already active")
        if not 0 < duration_seconds <= 8 * 60 * 60:
            raise ValueError("focus duration must be between 1 second and 8 hours")
        now = datetime.now()
        self._session = FocusSession(
            id=uuid4().hex[:8],
            goal=goal.strip(),
            started_at=now,
            ends_at=now + timedelta(seconds=duration_seconds),
            duration_seconds=duration_seconds,
        )
        self._deadline = self._clock() + duration_seconds
        return self._session

    def finish(self) -> FocusSession | None:
        session, self._session = self._session, None
        self._deadline = None
        return session

    def poll(self) -> FocusSession | None:
        if self._session is not None and self.seconds_remaining() == 0:
            return self.finish()
        return None
