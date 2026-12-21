import json

from core import Core
from plugins.manager import PluginManager
from tools.manager import ToolManager


def _write_greeter_plugin(root):
    plugin_dir = root / "greeter"
    plugin_dir.mkdir()
    manifest = {"name": "Greeter", "version": "1.0.0", "entry_point": "plugin.py"}
    (plugin_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (plugin_dir / "plugin.py").write_text(
        "from tools.base import Tool\n"
        "\n"
        "class GreetTool(Tool):\n"
        "    name = 'greet'\n"
        "\n"
        "    def execute(self, who):\n"
        "        return f'hello {who}'\n"
        "\n"
        "def register(core, tools):\n"
        "    tools.register(GreetTool())\n",
        encoding="utf-8",
    )


def _make_core(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()
    return core


def test_load_all_registers_tools_from_plugin(tmp_path, monkeypatch):
    plugins_root = tmp_path / "plugin_source"
    plugins_root.mkdir()
    _write_greeter_plugin(plugins_root)

    core = _make_core(tmp_path, monkeypatch)
    tools = ToolManager(core)
    manager = PluginManager(core, tools)

    try:
        manager.load_all(plugins_root)

        assert tools.has("greet")
        assert tools.execute("greet", who="jarvis") == "hello jarvis"
        assert "Greeter" in manager.loaded()
    finally:
        core.shutdown()


def _write_module_dependent_plugin(root):
    """Mirrors the real desktop_tools/memory_tools shape: register() pulls
    another already-registered Core module via get_module() before wrapping
    it in a Tool."""
    plugin_dir = root / "labeler"
    plugin_dir.mkdir()
    manifest = {"name": "Labeler", "version": "1.0.0", "entry_point": "plugin.py"}
    (plugin_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (plugin_dir / "plugin.py").write_text(
        "from tools.base import Tool\n"
        "\n"
        "class LabelTool(Tool):\n"
        "    name = 'label'\n"
        "\n"
        "    def __init__(self, prefix_provider):\n"
        "        self._prefix_provider = prefix_provider\n"
        "\n"
        "    def execute(self, text):\n"
        "        return f'{self._prefix_provider.prefix}{text}'\n"
        "\n"
        "def register(core, tools):\n"
        "    prefix_provider = core.get_module('prefix_provider')\n"
        "    tools.register(LabelTool(prefix_provider))\n",
        encoding="utf-8",
    )


def test_load_all_registers_a_tool_depending_on_another_core_module(tmp_path, monkeypatch):
    plugins_root = tmp_path / "plugin_source"
    plugins_root.mkdir()
    _write_module_dependent_plugin(plugins_root)

    core = _make_core(tmp_path, monkeypatch)

    class PrefixProvider:
        prefix = ">> "

    core.register_module("prefix_provider", PrefixProvider())
    tools = ToolManager(core)
    manager = PluginManager(core, tools)

    try:
        manager.load_all(plugins_root)

        assert tools.execute("label", text="hi") == ">> hi"
    finally:
        core.shutdown()


def test_load_all_on_empty_directory_is_a_noop(tmp_path, monkeypatch):
    core = _make_core(tmp_path, monkeypatch)
    tools = ToolManager(core)
    manager = PluginManager(core, tools)

    try:
        manager.load_all(tmp_path / "no-plugins-here")

        assert manager.loaded() == {}
    finally:
        core.shutdown()
