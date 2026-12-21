import pytest

from core import Core, PermissionCategory, PermissionDenied, PermissionLevel
from tools.base import Tool
from tools.manager import ToolManager, ToolNotFound


class EchoTool(Tool):
    name = "echo"

    def execute(self, text: str) -> str:
        return text


class CameraTool(Tool):
    name = "camera.snap"
    required_permission = PermissionCategory.CAMERA

    def execute(self) -> str:
        return "snapped"


def _make_core(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()
    return core


def test_register_and_execute(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    tools = ToolManager(core)
    tools.register(EchoTool())

    try:
        assert tools.execute("echo", text="hi") == "hi"
    finally:
        core.shutdown()


def test_execute_unregistered_tool_raises(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    tools = ToolManager(core)

    try:
        with pytest.raises(ToolNotFound):
            tools.execute("does-not-exist")
    finally:
        core.shutdown()


def test_permission_gated_tool_blocked_by_default(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    tools = ToolManager(core)
    tools.register(CameraTool())

    try:
        with pytest.raises(PermissionDenied):
            tools.execute("camera.snap")
    finally:
        core.shutdown()


def test_permission_gated_tool_allowed_once_granted(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    tools = ToolManager(core)
    tools.register(CameraTool())
    core.get_service("permissions").grant(PermissionCategory.CAMERA, PermissionLevel.ALLOW_ALWAYS)

    try:
        assert tools.execute("camera.snap") == "snapped"
    finally:
        core.shutdown()


def test_execute_publishes_tool_executed(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    tools = ToolManager(core)
    tools.register(EchoTool())
    received = []
    core.subscribe("ToolExecuted", received.append)

    try:
        tools.execute("echo", text="hi")

        assert len(received) == 1
        assert received[0].payload == {"tool": "echo"}
    finally:
        core.shutdown()


def test_has_reflects_registration(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    tools = ToolManager(core)

    assert tools.has("echo") is False
    tools.register(EchoTool())
    assert tools.has("echo") is True

    core.shutdown()
