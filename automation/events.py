from __future__ import annotations

from dataclasses import dataclass
from queue import Queue
from typing import Callable
from uuid import uuid4

from core.engine import Core
from core.events import Event


@dataclass(frozen=True)
class EventRule:
    id: str
    event_type: str
    title: str
    message: str


class EventAutomation:
    """Session-only event-to-notification rules delivered through a queue."""

    def __init__(self, core: Core, due_events: Queue[EventRule]) -> None:
        self._core = core
        self._due_events = due_events
        self._handlers: dict[str, tuple[EventRule, Callable[[Event], None]]] = {}

    def add(self, event_type: str, title: str, message: str) -> EventRule:
        event_type, title, message = event_type.strip(), title.strip(), message.strip()
        if not event_type or not title or not message:
            raise ValueError("event type, title, and message must not be empty")
        rule = EventRule(uuid4().hex[:8], event_type, title, message)

        def handler(event: Event) -> None:
            if event.source == "automation" or event.payload.get("automation_rule") == rule.id:
                return
            self._due_events.put(rule)

        self._handlers[rule.id] = (rule, handler)
        self._core.subscribe(event_type, handler)
        return rule

    def list_rules(self) -> tuple[EventRule, ...]:
        return tuple(rule for rule, _ in self._handlers.values())

    def remove(self, rule_id: str) -> bool:
        entry = self._handlers.pop(rule_id, None)
        if entry is None:
            return False
        rule, handler = entry
        self._core.unsubscribe(rule.event_type, handler)
        return True

    def close(self) -> None:
        for rule_id in tuple(self._handlers):
            self.remove(rule_id)
