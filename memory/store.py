from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from memory.models import MemoryCategory, MemoryRecord

_NO_PROJECT = ""  # sentinel: NULL would break composite-PK deduplication in SQLite


class MemoryStore:
    """SQLite-backed persistence for Session/Long-Term/Project/Preference/
    Skill Memory (DOC-004, v0.0.2 MVP Storage Backend decision).

    Working Memory is NOT here -- it stays in-process (see memory/working.py).
    """

    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self._path)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                category TEXT NOT NULL,
                project_id TEXT NOT NULL DEFAULT '',
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (category, project_id, key)
            )
            """
        )
        self._conn.commit()

    def store(
        self,
        category: MemoryCategory,
        key: str,
        value: Any,
        project_id: str | None = None,
    ) -> MemoryRecord:
        project_id_db = project_id or _NO_PROJECT
        now = datetime.now(timezone.utc).isoformat()

        existing = self._conn.execute(
            "SELECT created_at FROM memories WHERE category = ? AND project_id = ? AND key = ?",
            (category.value, project_id_db, key),
        ).fetchone()
        created_at = existing[0] if existing else now

        self._conn.execute(
            """
            INSERT INTO memories (category, project_id, key, value, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(category, project_id, key)
            DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
            """,
            (category.value, project_id_db, key, json.dumps(value), created_at, now),
        )
        self._conn.commit()

        return MemoryRecord(category=category, key=key, value=value, project_id=project_id)

    def retrieve(
        self, category: MemoryCategory, key: str, project_id: str | None = None
    ) -> Any:
        row = self._conn.execute(
            "SELECT value FROM memories WHERE category = ? AND project_id = ? AND key = ?",
            (category.value, project_id or _NO_PROJECT, key),
        ).fetchone()
        return json.loads(row[0]) if row else None

    def forget(
        self, category: MemoryCategory, key: str, project_id: str | None = None
    ) -> None:
        self._conn.execute(
            "DELETE FROM memories WHERE category = ? AND project_id = ? AND key = ?",
            (category.value, project_id or _NO_PROJECT, key),
        )
        self._conn.commit()

    def list_category(
        self, category: MemoryCategory, project_id: str | None = None
    ) -> dict[str, Any]:
        rows = self._conn.execute(
            "SELECT key, value FROM memories WHERE category = ? AND project_id = ?",
            (category.value, project_id or _NO_PROJECT),
        ).fetchall()
        return {key: json.loads(value) for key, value in rows}

    def close(self) -> None:
        self._conn.close()
