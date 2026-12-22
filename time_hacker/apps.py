from __future__ import annotations

from dataclasses import dataclass
from time import monotonic
from typing import Callable

from desktop.windows import WindowInfo


@dataclass(frozen=True)
class ActiveWindowChange:
    previous_title: str | None
    current_title: str


class ActiveWindowMonitor:
    """Poll active window titles and report changes without retaining history."""

    def __init__(
        self,
        get_active_window: Callable[[], WindowInfo | None],
        *,
        interval_seconds: float = 1.0,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        if interval_seconds <= 0:
            raise ValueError("interval_seconds must be positive")
        self._get_active_window = get_active_window
        self._interval = interval_seconds
        self._clock = clock
        self._last_poll: float | None = None
        self._current_title: str | None = None
        self._initialized = False

    @property
    def current_title(self) -> str | None:
        return self._current_title

    def poll(self) -> ActiveWindowChange | None:
        now = self._clock()
        if self._last_poll is not None and now - self._last_poll < self._interval:
            return None
        self._last_poll = now
        window = self._get_active_window()
        title = window.title.strip() if window and window.title.strip() else None
        if not self._initialized:
            self._initialized = True
            self._current_title = title
            return ActiveWindowChange(None, title) if title else None
        if title == self._current_title:
            return None
        previous = self._current_title
        self._current_title = title
        if title is None:
            return None
        return ActiveWindowChange(previous, title)
