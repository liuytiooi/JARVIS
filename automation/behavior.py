from __future__ import annotations

from dataclasses import dataclass
from time import monotonic
from typing import Callable
from uuid import uuid4


@dataclass(frozen=True)
class IdleRule:
    id: str
    delay_seconds: float
    title: str
    message: str


@dataclass
class _IdleState:
    rule: IdleRule
    fired: bool = False


class IdleAutomation:
    """Fire each idle rule once until new user activity rearms it."""

    def __init__(self, clock: Callable[[], float] = monotonic) -> None:
        self._clock = clock
        self._last_activity = clock()
        self._rules: dict[str, _IdleState] = {}

    def add(self, delay_seconds: float, title: str, message: str) -> IdleRule:
        if delay_seconds <= 0 or not title.strip() or not message.strip():
            raise ValueError("idle delay, title, and message must be valid")
        rule = IdleRule(uuid4().hex[:8], delay_seconds, title.strip(), message.strip())
        self._rules[rule.id] = _IdleState(rule)
        return rule

    def list_rules(self) -> tuple[IdleRule, ...]:
        return tuple(state.rule for state in self._rules.values())

    def remove(self, rule_id: str) -> bool:
        return self._rules.pop(rule_id, None) is not None

    def record_activity(self) -> None:
        self._last_activity = self._clock()
        for state in self._rules.values():
            state.fired = False

    def poll(self) -> tuple[IdleRule, ...]:
        now = self._clock()
        due: list[IdleRule] = []
        for state in self._rules.values():
            if not state.fired and now - self._last_activity >= state.rule.delay_seconds:
                state.fired = True
                due.append(state.rule)
        return tuple(due)
