from __future__ import annotations

from typing import Any


class ServiceRegistry:
    """Holds shared Core services (Logger, Config, Permission Service, Event
    Bus, ...) so modules look them up by name instead of importing globals
    (DOC-003, Service Registry)."""

    def __init__(self) -> None:
        self._services: dict[str, Any] = {}

    def register(self, name: str, service: Any) -> None:
        self._services[name] = service

    def get(self, name: str) -> Any:
        try:
            return self._services[name]
        except KeyError as exc:
            raise KeyError(f"Service not registered: {name}") from exc

    def has(self, name: str) -> bool:
        return name in self._services

    def unregister(self, name: str) -> None:
        self._services.pop(name, None)

    def names(self) -> list[str]:
        return list(self._services.keys())


class ModuleRegistry:
    """Tracks loaded modules (Memory, Workflow, Plugin Manager, ...)
    (DOC-003, Module Registry). Core knows a module exists; it never talks
    to one directly -- that happens over the Event Bus."""

    def __init__(self) -> None:
        self._modules: dict[str, Any] = {}

    def register(self, name: str, module: Any) -> None:
        if name in self._modules:
            raise ValueError(f"Module already registered: {name}")
        self._modules[name] = module

    def get(self, name: str) -> Any:
        try:
            return self._modules[name]
        except KeyError as exc:
            raise KeyError(f"Module not registered: {name}") from exc

    def has(self, name: str) -> bool:
        return name in self._modules

    def unregister(self, name: str) -> None:
        self._modules.pop(name, None)

    def names(self) -> list[str]:
        return list(self._modules.keys())
