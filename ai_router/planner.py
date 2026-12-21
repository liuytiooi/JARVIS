from __future__ import annotations

from ai_router.models import AIProviderError, AIRequest
from ai_router.router import AIRouter
from workflow.models import Task, WorkflowPlan
from workflow.planner import Planner


class AIRoutedPlanner:
    """Keep deterministic tools and route explicit public AI prompts."""

    def __init__(self, fallback: Planner, router: AIRouter) -> None:
        self._fallback = fallback
        self._router = router

    def plan(self, goal: str) -> WorkflowPlan:
        if goal.startswith("ask council "):
            prompt = goal[len("ask council "):].strip()
            if not prompt:
                return self._fallback.plan(goal)

            def _ask_council() -> str:
                try:
                    response = self._router.council(prompt)
                except AIProviderError as exc:
                    return f"(AI Council unavailable: {exc})"
                if response.confidence is None:
                    return response.text
                percentage = round(response.confidence * 100)
                basis = response.confidence_basis or "provider agreement estimate"
                return f"{response.text}\n\nCouncil agreement estimate: {percentage}% ({basis})."

            return WorkflowPlan(goal=goal, tasks=[Task(name="ai_council", action=_ask_council)])

        if goal.startswith("ask public "):
            prompt = goal[len("ask public "):].strip()
            if not prompt:
                return self._fallback.plan(goal)

            def _ask() -> str:
                try:
                    response = self._router.generate(
                        AIRequest(prompt=prompt, role="assistant", sensitive=False)
                    )
                except AIProviderError as exc:
                    return f"(AI Router unavailable: {exc})"
                return response.text

            return WorkflowPlan(goal=goal, tasks=[Task(name="ai_response", action=_ask)])

        if goal.startswith("ask private "):
            prompt = goal[len("ask private "):].strip()

            def _ask_private() -> str:
                try:
                    response = self._router.generate(
                        AIRequest(prompt=prompt, role="assistant", sensitive=True)
                    )
                except AIProviderError as exc:
                    return f"(AI Router unavailable: {exc})"
                return response.text

            return WorkflowPlan(goal=goal, tasks=[Task(name="private_ai_response", action=_ask_private)])

        return self._fallback.plan(goal)
