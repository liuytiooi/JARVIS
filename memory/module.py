from __future__ import annotations

from pathlib import Path
from typing import Any

from core.engine import Core
from core.events import Event
from core.logger import get_logger
from memory.models import MemoryCategory
from memory.store import MemoryStore
from memory.working import WorkingMemory

logger = get_logger("memory")


class MemoryModule:
    """DOC-004 Memory System, wired into Core's Module Registry (DOC-003).

    Working Memory stays in-process. Session/Long-Term/Project/Preference/
    Skill Memory persist through MemoryStore (SQLite). Every remember()/
    forget() publishes "MemoryUpdated" on the Core Event Bus -- DOC-003
    already lists it as an example event; this is the first module to
    actually emit it.
    """

    def __init__(self, core: Core, db_path: str | Path) -> None:
        self._core = core
        self.working = WorkingMemory()
        self._persistent = MemoryStore(db_path)

    def remember(
        self,
        category: MemoryCategory,
        key: str,
        value: Any,
        project_id: str | None = None,
    ) -> None:
        self._persistent.store(category, key, value, project_id=project_id)
        logger.user("Remembered %s/%s", category.value, key)
        self._core.publish(
            Event(
                type="MemoryUpdated",
                source="memory",
                payload={"category": category.value, "key": key, "project_id": project_id},
            )
        )

    def recall(
        self, category: MemoryCategory, key: str, project_id: str | None = None
    ) -> Any:
        return self._persistent.retrieve(category, key, project_id=project_id)

    def forget(
        self, category: MemoryCategory, key: str, project_id: str | None = None
    ) -> None:
        self._persistent.forget(category, key, project_id=project_id)
        logger.user("Forgot %s/%s", category.value, key)
        self._core.publish(
            Event(
                type="MemoryUpdated",
                source="memory",
                payload={
                    "category": category.value,
                    "key": key,
                    "project_id": project_id,
                    "deleted": True,
                },
            )
        )

    def list(
        self, category: MemoryCategory, project_id: str | None = None
    ) -> dict[str, Any]:
        return self._persistent.list_category(category, project_id=project_id)

    def close(self) -> None:
        self._persistent.close()
