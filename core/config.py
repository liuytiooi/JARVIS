from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

DEFAULT_SETTINGS: dict[str, Any] = {
    "log_level": "INFO",
    "log_dir": "logs",
    "voice_wake_words": ["jarvis", "자비스"],
    "ai_openai_model": "gpt-6.2-sol",
    "ai_anthropic_model": "claude-sonnet-5-5",
    "ai_google_model": "gemini-4-neon",
    "ai_provider_order": ["openai", "anthropic", "google"],
    "ai_local_base_url": "",
    "ai_local_model": "local-model",
    "time_hacker_distraction_keywords": ["youtube shorts", "tiktok", "instagram reels"],
}


class ConfigManager:
    """DOC-003 Configuration System.

    Secrets (API keys) live in `.env` and are read through `get_secret()`.
    Everything else (log level, ...) is a plain setting in `config.json`,
    never mixed with secrets.
    """

    def __init__(self, root: Path | None = None) -> None:
        self._root = root or Path.cwd()
        self._config_path = self._root / "config.json"
        self.reload()

    def reload(self) -> None:
        """Re-reads `.env` and `config.json` from disk, discarding any
        in-memory `set()` calls that were never `save()`d."""
        load_dotenv(self._root / ".env", override=True)

        self._settings = dict(DEFAULT_SETTINGS)
        if self._config_path.exists():
            self._settings.update(json.loads(self._config_path.read_text(encoding="utf-8")))

    def get(self, key: str, default: Any = None) -> Any:
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._settings[key] = value

    def save(self) -> None:
        self._config_path.write_text(json.dumps(self._settings, indent=2), encoding="utf-8")

    def get_secret(self, key: str) -> str | None:
        return os.environ.get(key)
