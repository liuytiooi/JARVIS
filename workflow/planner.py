from __future__ import annotations

from typing import Protocol

from tools.manager import ToolManager
from workflow.models import Task, WorkflowPlan


class Planner(Protocol):
    def plan(self, goal: str) -> WorkflowPlan: ...


class RuleBasedPlanner:
    """Stands in for the real AI Router (DOC-005) -- same role as DOC-019's
    "Mock AI Router". The AI Router itself is a much later phase (Foundation
    -> ... -> AI Router), so this recognizes a small fixed set of phrasings
    by keyword. Everything else becomes a single "respond" task that just
    echoes the input -- there is no reasoning here, only routing.

    Talks to Memory only through the Tool Manager (DOC-002's Workflow ->
    Tool Manager -> Module path) -- it no longer imports the memory package
    directly the way it did before Tool Manager existed.
    """

    def __init__(self, tools: ToolManager) -> None:
        self._tools = tools

    def plan(self, goal: str) -> WorkflowPlan:
        if goal.startswith("remember "):
            return self._plan_remember(goal)
        if goal.startswith("recall "):
            return self._plan_recall(goal)
        if goal.startswith("notify "):
            return self._plan_notify(goal)
        if goal.startswith("say "):
            return self._plan_say(goal)
        if goal == "cursor":
            return self._plan_cursor(goal)
        if goal == "camera":
            return self._plan_camera(goal)
        return self._plan_respond(goal)

    def _plan_remember(self, goal: str) -> WorkflowPlan:
        key, _, value = goal[len("remember "):].partition("=")
        key, value = key.strip(), value.strip()

        def _remember() -> str:
            return self._tools.execute("memory.remember", key=key, value=value)

        return WorkflowPlan(goal=goal, tasks=[Task(name="remember", action=_remember)])

    def _plan_recall(self, goal: str) -> WorkflowPlan:
        key = goal[len("recall "):].strip()

        def _recall() -> object:
            return self._tools.execute("memory.recall", key=key)

        return WorkflowPlan(goal=goal, tasks=[Task(name="recall", action=_recall)])

    def _plan_notify(self, goal: str) -> WorkflowPlan:
        title, _, message = goal[len("notify "):].partition("|")
        title, message = title.strip(), message.strip()

        def _notify() -> str:
            return self._tools.execute("desktop.notify", title=title, message=message)

        return WorkflowPlan(goal=goal, tasks=[Task(name="notify", action=_notify)])

    def _plan_say(self, goal: str) -> WorkflowPlan:
        text = goal[len("say "):].strip()

        def _say() -> str:
            return self._tools.execute("voice.speak", text=text)

        return WorkflowPlan(goal=goal, tasks=[Task(name="say", action=_say)])

    def _plan_cursor(self, goal: str) -> WorkflowPlan:
        def _cursor() -> str:
            return self._tools.execute("vision.cursor")

        return WorkflowPlan(goal=goal, tasks=[Task(name="cursor", action=_cursor)])

    def _plan_camera(self, goal: str) -> WorkflowPlan:
        def _capture() -> str:
            return self._tools.execute("vision.camera.capture")

        return WorkflowPlan(goal=goal, tasks=[Task(name="camera_capture", action=_capture)])

    def _plan_respond(self, goal: str) -> WorkflowPlan:
        def _respond() -> str:
            return f"(no AI Router yet -- received: {goal!r})"

        return WorkflowPlan(goal=goal, tasks=[Task(name="respond", action=_respond)])
