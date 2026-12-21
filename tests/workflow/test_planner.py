from workflow.planner import RuleBasedPlanner


class FakeToolManager:
    """A minimal stand-in for ToolManager -- the planner only ever calls
    execute(name, **kwargs), so a real ToolManager (Core, permissions,
    registered Tools) isn't needed to test routing logic."""

    def __init__(self) -> None:
        self.calls: list[tuple] = []
        self._canned: dict[str, object] = {}

    def canned(self, name: str, value: object) -> None:
        self._canned[name] = value

    def execute(self, name: str, **kwargs):
        self.calls.append((name, kwargs))
        return self._canned.get(name)


def test_remember_goal_produces_task_that_calls_memory_remember_tool():
    tools = FakeToolManager()
    planner = RuleBasedPlanner(tools)

    plan = planner.plan("remember name=jarvis")

    assert len(plan.tasks) == 1
    assert plan.tasks[0].name == "remember"

    plan.tasks[0].action()

    assert tools.calls == [("memory.remember", {"key": "name", "value": "jarvis"})]


def test_recall_goal_produces_task_that_calls_memory_recall_tool():
    tools = FakeToolManager()
    tools.canned("memory.recall", "jarvis")
    planner = RuleBasedPlanner(tools)

    plan = planner.plan("recall name")

    assert plan.tasks[0].name == "recall"
    assert plan.tasks[0].action() == "jarvis"
    assert tools.calls == [("memory.recall", {"key": "name"})]


def test_notify_goal_produces_task_that_calls_desktop_notify_tool():
    tools = FakeToolManager()
    planner = RuleBasedPlanner(tools)

    plan = planner.plan("notify Title|Hello there")

    assert plan.tasks[0].name == "notify"
    plan.tasks[0].action()

    assert tools.calls == [("desktop.notify", {"title": "Title", "message": "Hello there"})]


def test_say_goal_produces_task_that_calls_voice_speak_tool():
    tools = FakeToolManager()
    planner = RuleBasedPlanner(tools)

    plan = planner.plan("say hello there")

    assert plan.tasks[0].name == "say"
    plan.tasks[0].action()

    assert tools.calls == [("voice.speak", {"text": "hello there"})]


def test_cursor_goal_produces_task_that_calls_vision_cursor_tool():
    tools = FakeToolManager()
    planner = RuleBasedPlanner(tools)

    plan = planner.plan("cursor")

    assert plan.tasks[0].name == "cursor"
    plan.tasks[0].action()

    assert tools.calls == [("vision.cursor", {})]


def test_camera_goal_produces_task_that_calls_camera_capture_tool():
    tools = FakeToolManager()
    tools.canned("vision.camera.capture", "camera frame captured (640x480)")
    planner = RuleBasedPlanner(tools)

    plan = planner.plan("camera")

    assert plan.tasks[0].name == "camera_capture"
    assert plan.tasks[0].action() == "camera frame captured (640x480)"
    assert tools.calls == [("vision.camera.capture", {})]


def test_unknown_goal_falls_back_to_respond_task_without_touching_tools():
    tools = FakeToolManager()
    planner = RuleBasedPlanner(tools)

    plan = planner.plan("what time is it?")

    assert plan.tasks[0].name == "respond"
    assert "what time is it?" in plan.tasks[0].action()
    assert tools.calls == []
