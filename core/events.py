from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import IntEnum
from typing import Any, Callable

logger = logging.getLogger("jarvis.core.events")


class Priority(IntEnum):
    """DOC-003 priority levels. Not yet enforced anywhere (no Task Queue /
    Scheduler in this slice) -- carried on events so the Workflow Engine
    step can use it later without a schema change."""

    BACKGROUND = 0
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass(frozen=True)
class Event:
    type: str
    payload: dict[str, Any] = field(default_factory=dict)
    source: str = "core"
    priority: Priority = Priority.NORMAL
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


EventHandler = Callable[[Event], None]


class EventBus:
    """Synchronous in-process pub/sub (DOC-003).

    Per the v0.0.2 "Event-Driven Architecture" principle, every module talks
    to the rest of JARVIS only through this bus -- never via direct calls
    across the layer boundary defined in DOC-002.
    """

    def __init__(self) -> None:
        self._subscribers: dict[str, list[EventHandler]] = {}

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        self._subscribers.setdefault(event_type, []).append(handler)

    def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        handlers = self._subscribers.get(event_type)
        if handlers and handler in handlers:
            handlers.remove(handler)

    def publish(self, event: Event) -> None:
        for handler in list(self._subscribers.get(event.type, ())):
            try:
                handler(event)
            except Exception:
                logger.exception("Event handler failed for %s", event.type)
