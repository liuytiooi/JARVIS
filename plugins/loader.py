from __future__ import annotations

import importlib.util
import json
import types
from pathlib import Path

from plugins.models import PluginManifest


class PluginLoadError(Exception):
    """Raised when a plugin's manifest or entry point is invalid."""


def discover(plugins_dir: str | Path) -> list[Path]:
    """Every subdirectory of `plugins_dir` that has a manifest.json.
    DOC-015: "the Plugin Loader scans the Plugin directory during
    startup." """
    root = Path(plugins_dir)
    if not root.exists():
        return []
    return sorted(p for p in root.iterdir() if p.is_dir() and (p / "manifest.json").exists())


def read_manifest(plugin_dir: Path) -> PluginManifest:
    manifest_path = plugin_dir / "manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    try:
        return PluginManifest(
            name=data["name"],
            version=data["version"],
            entry_point=data.get("entry_point", "plugin.py"),
            author=data.get("author", ""),
            description=data.get("description", ""),
            permissions=data.get("permissions", []),
        )
    except KeyError as exc:
        raise PluginLoadError(f"Invalid manifest in {plugin_dir}: missing {exc}") from exc


def load_module(plugin_dir: Path, manifest: PluginManifest) -> types.ModuleType:
    entry_path = plugin_dir / manifest.entry_point
    if not entry_path.exists():
        raise PluginLoadError(f"Entry point not found: {entry_path}")

    module_name = f"jarvis_plugin_{plugin_dir.name}"
    spec = importlib.util.spec_from_file_location(module_name, entry_path)
    if spec is None or spec.loader is None:
        raise PluginLoadError(f"Could not load plugin module: {entry_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
