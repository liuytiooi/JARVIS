from core import Core
from memory import MemoryCategory, MemoryModule


def _make_memory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()
    memory = MemoryModule(core, db_path=tmp_path / "memory.db")
    core.register_module("memory", memory)
    return core, memory


def test_remember_persists_through_the_store(tmp_path, monkeypatch):
    core, memory = _make_memory(tmp_path, monkeypatch)

    try:
        memory.remember(MemoryCategory.PREFERENCE, "theme", "dark")

        assert memory.recall(MemoryCategory.PREFERENCE, "theme") == "dark"
    finally:
        memory.close()
        core.shutdown()


def test_remember_publishes_memory_updated_event(tmp_path, monkeypatch):
    core, memory = _make_memory(tmp_path, monkeypatch)
    received = []
    core.subscribe("MemoryUpdated", received.append)

    try:
        memory.remember(MemoryCategory.PREFERENCE, "theme", "dark")

        assert len(received) == 1
        assert received[0].payload == {
            "category": "preference",
            "key": "theme",
            "project_id": None,
        }
    finally:
        memory.close()
        core.shutdown()


def test_forget_publishes_memory_updated_with_deleted_flag(tmp_path, monkeypatch):
    core, memory = _make_memory(tmp_path, monkeypatch)
    memory.remember(MemoryCategory.PREFERENCE, "theme", "dark")
    received = []
    core.subscribe("MemoryUpdated", received.append)

    try:
        memory.forget(MemoryCategory.PREFERENCE, "theme")

        assert len(received) == 1
        assert received[0].payload["deleted"] is True
    finally:
        memory.close()
        core.shutdown()


def test_working_memory_is_not_persisted(tmp_path, monkeypatch):
    core, memory = _make_memory(tmp_path, monkeypatch)

    try:
        memory.working.set("current_file", "main.py")

        assert memory.working.get("current_file") == "main.py"
        # Working Memory never touches the SQLite-backed categories.
        assert memory.recall(MemoryCategory.SESSION, "current_file") is None
    finally:
        memory.close()
        core.shutdown()


def test_registered_as_a_core_module(tmp_path, monkeypatch):
    core, memory = _make_memory(tmp_path, monkeypatch)

    try:
        assert core.get_module("memory") is memory
    finally:
        memory.close()
        core.shutdown()
