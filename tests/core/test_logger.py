import logging

from core.logger import get_logger, setup_logging


def test_get_logger_returns_child_of_jarvis_root(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    setup_logging(log_dir=tmp_path / "logs")

    logger = get_logger("workflow")

    assert logger.name == "jarvis.workflow"
    assert logger.parent is logging.getLogger("jarvis")


def test_child_logger_propagates_to_root_handlers(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    setup_logging(log_dir=tmp_path / "logs")

    logger = get_logger("memory")

    assert logger.propagate is True
