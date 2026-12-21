from __future__ import annotations

from pathlib import Path

from core.engine import Core
from core.logger import get_logger
from plugins.loader import PluginLoadError, discover, load_module, read_manifest
from plugins.models import PluginManifest
from tools.manager import ToolManager

logger = get_logger("plugins")


class PluginManager:
    """DOC-015 Plugin Manager, scoped to what v0.1 needs: discover plugin
    directories, validate their manifest, import their entry point, and
    call its register() function. Hot Reload, Sandbox, Trust Score, and
    Dependency Resolution between plugins are still DOC-015 Future
    Expansion -- nothing exercises any of them with exactly one plugin
    installed.
    """

    def __init__(self, core: Core, tools: ToolManager) -> None:
        self._core = core
        self._tools = tools
        self._loaded: dict[str, PluginManifest] = {}

    def load_all(self, plugins_dir: str | Path) -> None:
        for plugin_dir in discover(plugins_dir):
            self.load_one(plugin_dir)

    def load_one(self, plugin_dir: Path) -> None:
        manifest = read_manifest(plugin_dir)
        module = load_module(plugin_dir, manifest)

        register = getattr(module, "register", None)
        if register is None:
            raise PluginLoadError(f"Plugin {manifest.name!r} has no register() entry point")

        register(self._core, self._tools)
        self._loaded[manifest.name] = manifest
        logger.system("Plugin loaded: %s v%s", manifest.name, manifest.version)

    def loaded(self) -> dict[str, PluginManifest]:
        return dict(self._loaded)
