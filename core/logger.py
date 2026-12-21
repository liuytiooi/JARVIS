from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path

# DOC-003 logging categories. DEBUG/INFO/WARNING/ERROR already exist in the
# stdlib; SYSTEM and USER are custom levels for JARVIS-internal vs
# user-facing events.
SYSTEM = 25
USER = 15
logging.addLevelName(SYSTEM, "SYSTEM")
logging.addLevelName(USER, "USER")


def _system(self: logging.Logger, message: str, *args: object, **kwargs: object) -> None:
    if self.isEnabledFor(SYSTEM):
        self._log(SYSTEM, message, args, **kwargs)


def _user(self: logging.Logger, message: str, *args: object, **kwargs: object) -> None:
    if self.isEnabledFor(USER):
        self._log(USER, message, args, **kwargs)


logging.Logger.system = _system  # type: ignore[attr-defined]
logging.Logger.user = _user  # type: ignore[attr-defined]

_LEVELS = {
    "DEBUG": logging.DEBUG,
    "USER": USER,
    "INFO": logging.INFO,
    "SYSTEM": SYSTEM,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}

_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def setup_logging(log_dir: str | Path = "logs", level: str = "INFO") -> logging.Logger:
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger("jarvis")
    root.setLevel(_LEVELS.get(level.upper(), logging.INFO))
    root.handlers.clear()
    root.propagate = False

    formatter = logging.Formatter(_FORMAT)

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)

    file_handler = logging.handlers.RotatingFileHandler(
        log_path / "jarvis.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    return root


def get_logger(name: str) -> logging.Logger:
    """A child of the "jarvis" root logger, e.g. get_logger("workflow") ->
    "jarvis.workflow". Inherits the root's handlers and level through normal
    logging propagation -- no separate setup needed per module."""
    return logging.getLogger(f"jarvis.{name}")
