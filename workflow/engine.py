from __future__ import annotations

from core.engine import Core
from core.events import Event
from core.logger import get_logger
from core.state import SystemState
from workflow.models import WorkflowPlan, WorkflowResult, WorkflowState
from workflow.planner import Planner

logger = get_logger("workflow")


class WorkflowEngine:
    """DOC-006 Workflow Engine, scoped to what's reachable without a Tool
    Manager or AI Router (both land in later phases). Runs one Sequential
    plan at a time -- Parallel/Conditional/Interactive workflow types have
    no caller yet.

    Drives Core's Global State through the DOC-003 lifecycle and publishes
    its share of DOC-002's canonical event flow: IntentRecognized ->
    PlanCreated -> ResponseGenerated. ("UserRequested" is published by the
    caller -- that's the Interaction layer's job. "ToolExecuted" is
    published by ToolManager itself, since it's the thing that actually
    executed the tool -- not every Task goes through a real Tool, so
    WorkflowEngine can't claim that event on a Task's behalf. "MemoryUpdated"
    is published by MemoryModule when a Tool happens to touch memory.)
    """

    def __init__(self, core: Core, planner: Planner) -> None:
        self._core = core
        self._planner = planner

    def run(self, goal: str) -> WorkflowResult:
        self._core.set_state(SystemState.UNDERSTANDING)
        self._core.publish(Event(type="IntentRecognized", source="workflow", payload={"goal": goal}))

        self._core.set_state(SystemState.PLANNING)
        plan = self._planner.plan(goal)
        self._core.publish(
            Event(
                type="PlanCreated",
                source="workflow",
                payload={"goal": goal, "tasks": [task.name for task in plan.tasks]},
            )
        )

        self._core.set_state(SystemState.WORKING)
        results, failure = self._run_tasks(plan)

        if failure is not None:
            return self._finish_failed(goal, results, failure)
        return self._finish_completed(goal, results)

    def _run_tasks(self, plan: WorkflowPlan) -> tuple[list[object], str | None]:
        results: list[object] = []
        for task in plan.tasks:
            try:
                result = task.action()
            except Exception:
                logger.exception("Task %s failed, retrying once", task.name)
                try:
                    result = task.action()
                except Exception as retry_exc:
                    return results, str(retry_exc)

            results.append(result)
        return results, None

    def _finish_completed(self, goal: str, results: list[object]) -> WorkflowResult:
        self._core.set_state(SystemState.RESPONDING)
        self._core.publish(
            Event(
                type="ResponseGenerated",
                source="workflow",
                payload={"goal": goal, "success": True, "results": results},
            )
        )
        self._core.set_state(SystemState.IDLE)
        return WorkflowResult(goal=goal, state=WorkflowState.COMPLETED, results=results)

    def _finish_failed(self, goal: str, results: list[object], error: str) -> WorkflowResult:
        self._core.set_state(SystemState.ERROR)
        self._core.publish(
            Event(
                type="ResponseGenerated",
                source="workflow",
                payload={"goal": goal, "success": False, "error": error},
            )
        )
        self._core.set_state(SystemState.IDLE)
        return WorkflowResult(goal=goal, state=WorkflowState.FAILED, results=results, error=error)
