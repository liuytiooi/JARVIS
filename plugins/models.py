from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PluginManifest:
    """DOC-015 Plugin Manifest -- Identity, Permissions, Version, Entry
    Point. Dependencies/Compatibility fields are skipped for now: nothing
    exercises multi-plugin dependencies yet with exactly one plugin
    installed (DOC-015 Future Expansion)."""

    name: str
    version: str
    entry_point: str = "plugin.py"
    author: str = ""
    description: str = ""
    permissions: list[str] = field(default_factory=list)
