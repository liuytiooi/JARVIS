from __future__ import annotations

from enum import Enum
from threading import RLock

from core.events import Event, EventBus


class SystemState(Enum):
    """DOC-003 lifecycle states."""

    OFFLINE = "OFFLINE"
    BOOTING = "BOOTING"
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    IDLE = "IDLE"
    LISTENING = "LISTENING"
    UNDERSTANDING = "UNDERSTANDING"
    PLANNING = "PLANNING"
    WORKING = "WORKING"
    RESPONDING = "RESPONDING"
    LEARNING = "LEARNING"
    ERROR = "ERROR"


class StateManager:
    """Owns the single Global State of JARVIS (DOC-003).

    Per the v0.0.2 amendment, Orb (DOC-012) and Voice (DOC-010) do not own
    competing state machines -- they subscribe to "StateChanged" and render
    whatever this manager reports. There is exactly one Global State.
    """

    def __init__(self, event_bus: EventBus) -> None:
        self._event_bus = event_bus
        self._state = SystemState.OFFLINE
        self._lock = RLock()

    @property
    def state(self) -> SystemState:
        with self._lock:
            return self._state

    def transition(self, new_state: SystemState) -> None:
        with self._lock:
            previous = self._state
            if previous == new_state:
                return
            self._state = new_state

        self._event_bus.publish(
            Event(
                type="StateChanged",
                source="core.state",
                payload={"previous": previous.value, "current": new_state.value},
            )
        )
