from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from threading import Lock, Timer
from typing import Callable
from uuid import uuid4


@dataclass(frozen=True)
class Reminder:
    id: str
    title: str
    message: str
    due_at: datetime


@dataclass
class _ScheduledReminder:
    reminder: Reminder
    timer: Timer


class ReminderScheduler:
    """In-memory, cancellable one-shot reminders for the current app session."""

    def __init__(self, timer_factory: Callable[..., Timer] = Timer) -> None:
        self._timer_factory = timer_factory
        self._jobs: dict[str, _ScheduledReminder] = {}
        self._lock = Lock()
        self._closed = False

    def schedule_after(
        self, delay_seconds: float, title: str, message: str, on_due: Callable[[Reminder], None]
    ) -> Reminder:
        if delay_seconds <= 0:
            raise ValueError("delay_seconds must be positive")
        if not title.strip() or not message.strip():
            raise ValueError("title and message must not be empty")
        reminder = Reminder(
            id=uuid4().hex[:8],
            title=title.strip(),
            message=message.strip(),
            due_at=datetime.now() + timedelta(seconds=delay_seconds),
        )

        def fire() -> None:
            with self._lock:
                job = self._jobs.pop(reminder.id, None)
            if job is not None:
                on_due(reminder)

        timer = self._timer_factory(delay_seconds, fire)
        timer.daemon = True
        with self._lock:
            if self._closed:
                raise RuntimeError("reminder scheduler is closed")
            self._jobs[reminder.id] = _ScheduledReminder(reminder, timer)
        timer.start()
        return reminder

    def list_reminders(self) -> tuple[Reminder, ...]:
        with self._lock:
            return tuple(
                sorted((job.reminder for job in self._jobs.values()), key=lambda item: item.due_at)
            )

    def cancel(self, reminder_id: str) -> bool:
        with self._lock:
            job = self._jobs.pop(reminder_id, None)
        if job is None:
            return False
        job.timer.cancel()
        return True

    def close(self) -> None:
        with self._lock:
            self._closed = True
            jobs, self._jobs = tuple(self._jobs.values()), {}
        for job in jobs:
            job.timer.cancel()
