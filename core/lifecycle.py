from __future__ import annotations

import logging

from core.config import ConfigManager
from core.events import Event, EventBus
from core.logger import setup_logging
from core.permissions import PermissionService
from core.registry import ModuleRegistry, ServiceRegistry
from core.state import StateManager, SystemState


class LifecycleManager:
    """Boots and shuts down Core in the order DOC-003 defines:
    OFFLINE -> BOOTING -> INITIALIZING -> READY -> IDLE."""

    def __init__(self) -> None:
        self.event_bus = EventBus()
        self.state = StateManager(self.event_bus)
        self.services = ServiceRegistry()
        self.modules = ModuleRegistry()
        self.config: ConfigManager | None = None
        self.logger: logging.Logger | None = None

    def start(self) -> None:
        self.state.transition(SystemState.BOOTING)

        self.config = ConfigManager()
        self.logger = setup_logging(
            log_dir=self.config.get("log_dir", "logs"),
            level=self.config.get("log_level", "INFO"),
        )
        self.logger.system("Core booting")  # type: ignore[attr-defined]

        self.state.transition(SystemState.INITIALIZING)

        permissions = PermissionService()
        self.services.register("config", self.config)
        self.services.register("logger", self.logger)
        self.services.register("permissions", permissions)
        self.services.register("event_bus", self.event_bus)

        self.logger.system(  # type: ignore[attr-defined]
            "Core services registered: %s", ", ".join(self.services.names())
        )

        self.state.transition(SystemState.READY)
        self.state.transition(SystemState.IDLE)
        self.logger.system("Core ready")  # type: ignore[attr-defined]

    def shutdown(self) -> None:
        if self.logger:
            self.logger.system("Core shutting down")  # type: ignore[attr-defined]
        self.event_bus.publish(Event(type="ShutdownRequested", source="core.lifecycle"))
        self.state.transition(SystemState.OFFLINE)
