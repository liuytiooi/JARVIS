from __future__ import annotations

from typing import Any

from core.events import Event, EventHandler
from core.lifecycle import LifecycleManager
from core.state import SystemState


class Core:
    """The Core facade (DOC-003). Coordination only -- no business logic.

    Every future module (Memory, Workflow, Plugin Manager, ...) is handed
    this object and talks to the rest of the system only through it: state,
    the event bus, and the service/module registries.
    """

    def __init__(self) -> None:
        self._lifecycle = LifecycleManager()

    def start(self) -> None:
        self._lifecycle.start()

    def shutdown(self) -> None:
        self._lifecycle.shutdown()

    @property
    def state(self) -> SystemState:
        return self._lifecycle.state.state

    def set_state(self, state: SystemState) -> None:
        self._lifecycle.state.transition(state)

    def publish(self, event: Event) -> None:
        self._lifecycle.event_bus.publish(event)

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        self._lifecycle.event_bus.subscribe(event_type, handler)

    def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        self._lifecycle.event_bus.unsubscribe(event_type, handler)

    def get_service(self, name: str) -> Any:
        return self._lifecycle.services.get(name)

    def register_module(self, name: str, module: Any) -> None:
        self._lifecycle.modules.register(name, module)

    def get_module(self, name: str) -> Any:
        return self._lifecycle.modules.get(name)

    def health(self) -> dict[str, Any]:
        """A snapshot of what Core currently knows about itself: state, and
        which services/modules are actually registered. It reports what's
        loaded, not what "should" be loaded -- there is no canonical list of
        expected modules yet (that needs a real Module Dependency Graph,
        deferred until there's more than one real module to check)."""
        return {
            "state": self.state.value,
            "services": {name: "OK" for name in self._lifecycle.services.names()},
            "modules": {name: "OK" for name in self._lifecycle.modules.names()},
        }
