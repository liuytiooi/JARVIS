from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class MemoryCategory(Enum):
    """DOC-004 memory types persisted for v0.1 (per the v0.0.2 MVP Storage
    Backend decision). Semantic/Episodic/Reflection Memory are deferred --
    they depend on the Knowledge Graph / embeddings work DOC-004 marks as
    Future Expansion."""

    SESSION = "session"
    LONG_TERM = "long_term"
    PROJECT = "project"
    PREFERENCE = "preference"
    SKILL = "skill"


@dataclass(frozen=True)
class MemoryRecord:
    category: MemoryCategory
    key: str
    value: Any
    project_id: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
