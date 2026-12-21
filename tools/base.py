from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from core.permissions import PermissionCategory


class Tool(ABC):
    """DOC-007 Tool Interface. A Tool is the execution unit a Plugin
    delivers (DOC-015, v0.0.2 amendment) -- registered once with the Tool
    Manager, then invoked by name.

    `initialize`/`validate`/`shutdown` default to no-ops so a simple Tool
    only has to implement `execute`.
    """

    name: str
    required_permission: PermissionCategory | None = None

    def initialize(self) -> None:
        pass

    @abstractmethod
    def execute(self, **kwargs: Any) -> Any: ...

    def validate(self, **kwargs: Any) -> None:
        pass

    def shutdown(self) -> None:
        pass
