from memory.working import WorkingMemory


def test_set_and_get():
    working = WorkingMemory()

    working.set("current_file", "main.py")

    assert working.get("current_file") == "main.py"


def test_get_missing_key_returns_default():
    working = WorkingMemory()

    assert working.get("missing") is None
    assert working.get("missing", "fallback") == "fallback"


def test_forget_removes_key():
    working = WorkingMemory()
    working.set("current_file", "main.py")

    working.forget("current_file")

    assert working.get("current_file") is None


def test_clear_removes_everything():
    working = WorkingMemory()
    working.set("a", 1)
    working.set("b", 2)

    working.clear()

    assert working.get("a") is None
    assert working.get("b") is None
