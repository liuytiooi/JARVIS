from memory.models import MemoryCategory
from memory.store import MemoryStore


def test_store_and_retrieve_round_trip(tmp_path):
    store = MemoryStore(tmp_path / "memory.db")

    store.store(MemoryCategory.PREFERENCE, "theme", "dark")

    assert store.retrieve(MemoryCategory.PREFERENCE, "theme") == "dark"


def test_retrieve_missing_key_returns_none(tmp_path):
    store = MemoryStore(tmp_path / "memory.db")

    assert store.retrieve(MemoryCategory.PREFERENCE, "does-not-exist") is None


def test_store_overwrites_rather_than_duplicates(tmp_path):
    """Regression guard for the NULL-vs-'' project_id sentinel decision --
    SQLite's composite PRIMARY KEY treats NULL != NULL, so repeated writes
    with a NULL project_id would silently stop deduplicating."""
    store = MemoryStore(tmp_path / "memory.db")

    store.store(MemoryCategory.PREFERENCE, "theme", "dark")
    store.store(MemoryCategory.PREFERENCE, "theme", "light")

    assert store.retrieve(MemoryCategory.PREFERENCE, "theme") == "light"
    assert store.list_category(MemoryCategory.PREFERENCE) == {"theme": "light"}


def test_forget_removes_key(tmp_path):
    store = MemoryStore(tmp_path / "memory.db")
    store.store(MemoryCategory.SESSION, "scratch", "value")

    store.forget(MemoryCategory.SESSION, "scratch")

    assert store.retrieve(MemoryCategory.SESSION, "scratch") is None


def test_list_category_returns_all_keys(tmp_path):
    store = MemoryStore(tmp_path / "memory.db")
    store.store(MemoryCategory.SKILL, "deploy", {"steps": 3})
    store.store(MemoryCategory.SKILL, "debug", {"steps": 5})

    assert store.list_category(MemoryCategory.SKILL) == {
        "deploy": {"steps": 3},
        "debug": {"steps": 5},
    }


def test_project_scoped_keys_are_isolated(tmp_path):
    store = MemoryStore(tmp_path / "memory.db")

    store.store(MemoryCategory.PROJECT, "status", "started", project_id="jarvis")
    store.store(MemoryCategory.PROJECT, "status", "finished", project_id="other")

    assert store.retrieve(MemoryCategory.PROJECT, "status", project_id="jarvis") == "started"
    assert store.retrieve(MemoryCategory.PROJECT, "status", project_id="other") == "finished"
    assert store.retrieve(MemoryCategory.PROJECT, "status") is None  # no project_id -> unrelated


def test_persists_across_reconnect(tmp_path):
    db_path = tmp_path / "memory.db"
    first = MemoryStore(db_path)
    first.store(MemoryCategory.LONG_TERM, "goal", "ship v1.0")
    first.close()

    second = MemoryStore(db_path)

    assert second.retrieve(MemoryCategory.LONG_TERM, "goal") == "ship v1.0"
