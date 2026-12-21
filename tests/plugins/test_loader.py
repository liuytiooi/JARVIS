import json

import pytest

from plugins.loader import PluginLoadError, discover, load_module, read_manifest


def _write_plugin(root, name="sample", entry_point="plugin.py", extra_manifest=None):
    plugin_dir = root / name
    plugin_dir.mkdir()
    manifest = {"name": "Sample Plugin", "version": "1.0.0", "entry_point": entry_point}
    if extra_manifest:
        manifest.update(extra_manifest)
    (plugin_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (plugin_dir / entry_point).write_text(
        "def register(core, tools):\n    pass\n", encoding="utf-8"
    )
    return plugin_dir


def test_discover_finds_plugin_directories_with_manifest(tmp_path):
    _write_plugin(tmp_path, "sample")
    (tmp_path / "not_a_plugin").mkdir()  # no manifest.json -> not a plugin

    found = discover(tmp_path)

    assert [p.name for p in found] == ["sample"]


def test_discover_returns_empty_list_for_missing_directory(tmp_path):
    assert discover(tmp_path / "does-not-exist") == []


def test_read_manifest_parses_fields(tmp_path):
    plugin_dir = _write_plugin(
        tmp_path, extra_manifest={"author": "me", "permissions": ["filesystem"]}
    )

    manifest = read_manifest(plugin_dir)

    assert manifest.name == "Sample Plugin"
    assert manifest.version == "1.0.0"
    assert manifest.author == "me"
    assert manifest.permissions == ["filesystem"]


def test_read_manifest_missing_required_field_raises(tmp_path):
    plugin_dir = tmp_path / "broken"
    plugin_dir.mkdir()
    (plugin_dir / "manifest.json").write_text(json.dumps({"name": "Broken"}), encoding="utf-8")

    with pytest.raises(PluginLoadError):
        read_manifest(plugin_dir)


def test_load_module_executes_entry_point(tmp_path):
    plugin_dir = _write_plugin(tmp_path)
    manifest = read_manifest(plugin_dir)

    module = load_module(plugin_dir, manifest)

    assert hasattr(module, "register")


def test_load_module_missing_entry_point_raises(tmp_path):
    plugin_dir = _write_plugin(tmp_path)
    manifest = read_manifest(plugin_dir)
    (plugin_dir / "plugin.py").unlink()

    with pytest.raises(PluginLoadError):
        load_module(plugin_dir, manifest)
