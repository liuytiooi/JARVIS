import json
from pathlib import Path

from core.config import ConfigManager


def test_reload_picks_up_changed_config_json(tmp_path):
    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps({"log_level": "INFO"}), encoding="utf-8")
    manager = ConfigManager(root=tmp_path)
    assert manager.get("log_level") == "INFO"

    config_path.write_text(json.dumps({"log_level": "DEBUG"}), encoding="utf-8")
    manager.reload()

    assert manager.get("log_level") == "DEBUG"


def test_reload_discards_unsaved_set_calls(tmp_path):
    manager = ConfigManager(root=tmp_path)
    manager.set("log_level", "DEBUG")

    manager.reload()

    assert manager.get("log_level") == "INFO"  # back to default, never saved


def test_api_secret_names_match_env_example(tmp_path, monkeypatch):
    names = {
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY",
        "GOOGLE_API_KEY",
        "SUNO_API_KEY",
    }
    example_names = {
        line.split("=", 1)[0]
        for line in (Path(__file__).resolve().parents[2] / ".env.example")
        .read_text(encoding="utf-8")
        .splitlines()
        if "=" in line and line.strip()
    }
    # Exercise the same names through ConfigManager without exposing real keys.
    manager = ConfigManager(root=tmp_path)
    for name in names:
        monkeypatch.setenv(name, f"dummy-{name.lower()}")
        assert manager.get_secret(name) == f"dummy-{name.lower()}"

    assert names <= example_names
