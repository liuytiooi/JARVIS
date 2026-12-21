from ai_router.models import AIResponse
from ai_router.planner import AIRoutedPlanner
from workflow.models import WorkflowPlan


class _FallbackPlanner:
    def plan(self, goal: str) -> WorkflowPlan:
        return WorkflowPlan(goal=goal, tasks=[])


class _FakeRouter:
    def __init__(self) -> None:
        self.requests = []

    def generate(self, request):
        self.requests.append(request)
        return AIResponse("answer", "fake", "fake-model")


def test_only_explicit_public_prompt_routes_to_remote_ai():
    router = _FakeRouter()
    planner = AIRoutedPlanner(_FallbackPlanner(), router)

    plan = planner.plan("ask public explain the project")

    assert plan.tasks[0].action() == "answer"
    assert router.requests[0].prompt == "explain the project"
    assert router.requests[0].sensitive is False
    assert planner.plan("ordinary local command").tasks == []
    assert len(router.requests) == 1


def test_private_prompt_is_marked_sensitive_for_local_only_routing():
    router = _FakeRouter()
    planner = AIRoutedPlanner(_FallbackPlanner(), router)

    plan = planner.plan("ask private summarize this")
    plan.tasks[0].action()

    assert router.requests[0].sensitive is True


def test_council_command_routes_explicitly_to_council():
    router = _FakeRouter()
    planner = AIRoutedPlanner(_FallbackPlanner(), router)
    router.council = lambda prompt: AIResponse(
        "combined", "fake", "fake-model", 0.75, "provider agreement estimate"
    )

    plan = planner.plan("ask council compare options")

    assert "combined" in plan.tasks[0].action()
    assert "75%" in plan.tasks[0].action()
