from pathlib import Path

from core import Core, SystemState
from desktop import DesktopModule
from memory import MemoryModule
from plugins import PluginManager
from tools import ToolManager
from vision import NullCameraProvider, VisionModule
from voice import NullSTTProvider, VoiceModule
from workflow import RuleBasedPlanner, Task, WorkflowEngine, WorkflowPlan, WorkflowState

# The real, shipped plugins -- not hand-wired substitutes. Proves the whole
# stack (Core -> Memory/Desktop/Voice/Vision -> ToolManager -> PluginManager
# -> memory_tools/desktop_tools/voice_tools/vision_tools -> Workflow)
# actually works together, not just each piece in isolation.
_REPO_PLUGINS_DIR = Path(__file__).resolve().parents[2] / "plugins"


class _FakeTTS:
    """Voice_tools' register() needs a "voice" Core module to exist, but
    tests shouldn't actually synthesize speech on every run -- a fake TTS
    provider proves the wiring without touching SAPI."""

    def __init__(self) -> None:
        self.spoken: list[str] = []

    def speak(self, text: str) -> None:
        self.spoken.append(text)


def _make_workflow(tmp_path, monkeypatch, shared_tk_root):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()

    memory = MemoryModule(core, db_path=tmp_path / "memory.db")
    core.register_module("memory", memory)

    desktop = DesktopModule(core, root=shared_tk_root)
    core.register_module("desktop", desktop)

    voice = VoiceModule(core, stt=NullSTTProvider(), tts=_FakeTTS())
    core.register_module("voice", voice)

    # NullCameraProvider: no real camera on this machine (confirmed -- see
    # CHANGELOG). cursor()/capture_screen() don't need one at all.
    vision = VisionModule(core, camera=NullCameraProvider())
    core.register_module("vision", vision)

    tools = ToolManager(core)
    core.register_module("tools", tools)

    plugin_manager = PluginManager(core, tools)
    plugin_manager.load_all(_REPO_PLUGINS_DIR)
    core.register_module("plugins", plugin_manager)

    planner = RuleBasedPlanner(tools)
    workflow = WorkflowEngine(core, planner)
    core.register_module("workflow", workflow)

    return core, memory, desktop, tools, workflow


def _shutdown(core, memory, desktop, tools) -> None:
    tools.shutdown()
    desktop.shutdown()
    memory.close()
    core.shutdown()


def test_remember_then_recall_round_trip(tmp_path, monkeypatch, shared_tk_root):
    core, memory, desktop, tools, workflow = _make_workflow(tmp_path, monkeypatch, shared_tk_root)

    try:
        remember_result = workflow.run("remember foo=bar")
        recall_result = workflow.run("recall foo")

        assert remember_result.state == WorkflowState.COMPLETED
        assert recall_result.results == ["bar"]
    finally:
        _shutdown(core, memory, desktop, tools)


def test_run_publishes_the_canonical_event_flow_in_order(tmp_path, monkeypatch, shared_tk_root):
    core, memory, desktop, tools, workflow = _make_workflow(tmp_path, monkeypatch, shared_tk_root)
    order: list[str] = []
    for event_type in (
        "IntentRecognized",
        "PlanCreated",
        "ToolExecuted",
        "MemoryUpdated",
        "ResponseGenerated",
    ):
        core.subscribe(event_type, lambda _event, t=event_type: order.append(t))

    try:
        workflow.run("remember foo=bar")

        # MemoryUpdated fires *during* the "remember" task's execution (it's
        # a direct consequence of it), so it lands before ToolExecuted,
        # which ToolManager publishes right after the tool call returns --
        # DOC-002's diagram is a simplified illustration of the flow, not a
        # strict wire order.
        assert order == [
            "IntentRecognized",
            "PlanCreated",
            "MemoryUpdated",
            "ToolExecuted",
            "ResponseGenerated",
        ]
    finally:
        _shutdown(core, memory, desktop, tools)


def test_notify_goal_runs_through_the_real_desktop_tools_plugin(tmp_path, monkeypatch, shared_tk_root):
    core, memory, desktop, tools, workflow = _make_workflow(tmp_path, monkeypatch, shared_tk_root)

    try:
        result = workflow.run("notify Title|Hello")

        assert result.state == WorkflowState.COMPLETED
        assert result.results == ["notified: Title"]
    finally:
        _shutdown(core, memory, desktop, tools)


def test_say_goal_runs_through_the_real_voice_tools_plugin(tmp_path, monkeypatch, shared_tk_root):
    core, memory, desktop, tools, workflow = _make_workflow(tmp_path, monkeypatch, shared_tk_root)

    try:
        result = workflow.run("say hello there")

        assert result.state == WorkflowState.COMPLETED
        assert result.results == ["spoke: hello there"]
    finally:
        _shutdown(core, memory, desktop, tools)


def test_cursor_goal_runs_through_the_real_vision_tools_plugin(tmp_path, monkeypatch, shared_tk_root):
    core, memory, desktop, tools, workflow = _make_workflow(tmp_path, monkeypatch, shared_tk_root)

    try:
        result = workflow.run("cursor")

        assert result.state == WorkflowState.COMPLETED
        assert result.results[0].startswith("cursor at (")
    finally:
        _shutdown(core, memory, desktop, tools)


def test_failing_task_retries_once_then_fails_gracefully(tmp_path, monkeypatch, shared_tk_root):
    core, memory, desktop, tools, workflow = _make_workflow(tmp_path, monkeypatch, shared_tk_root)
    calls: list[int] = []

    def _boom() -> None:
        calls.append(1)
        raise RuntimeError("boom")

    class FailingPlanner:
        def plan(self, goal: str) -> WorkflowPlan:
            return WorkflowPlan(goal=goal, tasks=[Task(name="boom", action=_boom)])

    failing_workflow = WorkflowEngine(core, FailingPlanner())

    try:
        result = failing_workflow.run("do something risky")

        assert len(calls) == 2  # initial attempt + exactly one retry
        assert result.state == WorkflowState.FAILED
        assert result.error == "boom"
        assert core.state == SystemState.IDLE  # recovers, doesn't get stuck in ERROR
    finally:
        _shutdown(core, memory, desktop, tools)


def test_registered_as_a_core_module(tmp_path, monkeypatch, shared_tk_root):
    core, memory, desktop, tools, workflow = _make_workflow(tmp_path, monkeypatch, shared_tk_root)

    try:
        assert core.get_module("workflow") is workflow
    finally:
        _shutdown(core, memory, desktop, tools)
