from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


class WorkflowState(Enum):
    """DOC-006 workflow states. WAITING/PAUSED are named for fidelity to the
    doc even though nothing reaches them yet -- those belong to Interactive
    workflows, which are out of scope until something actually needs them."""

    QUEUED = "QUEUED"
    PLANNING = "PLANNING"
    WAITING = "WAITING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass
class Task:
    """One executable step in a plan. Just a callable closure -- there is no
    Tool class yet (that needs the Plugin/Tool Manager step)."""

    name: str
    action: Callable[[], Any]


@dataclass
class WorkflowPlan:
    goal: str
    tasks: list[Task] = field(default_factory=list)


@dataclass
class WorkflowResult:
    goal: str
    state: WorkflowState
    results: list[Any] = field(default_factory=list)
    error: str | None = None
