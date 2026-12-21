from __future__ import annotations

from typing import Any


class WorkingMemory:
    """DOC-004 Working Memory: temporary information for the current task
    only (current file, current command, ...). Purely in-process -- never
    written to SQLite, never survives a restart."""

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def forget(self, key: str) -> None:
        self._data.pop(key, None)

    def clear(self) -> None:
        self._data.clear()
