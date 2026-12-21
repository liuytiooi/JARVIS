from core import Core, Event, SystemState


def test_boot_reaches_idle_state(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()

    core.start()
    try:
        assert core.state == SystemState.IDLE
        assert core.get_service("logger") is not None
        assert core.get_service("config") is not None
        assert core.get_service("permissions") is not None
    finally:
        core.shutdown()


def test_publish_and_subscribe_end_to_end(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()
    received = []
    core.subscribe("UserRequested", received.append)

    try:
        core.publish(Event(type="UserRequested", source="test", payload={"text": "hi"}))

        assert len(received) == 1
        assert received[0].payload["text"] == "hi"
    finally:
        core.shutdown()


def test_shutdown_publishes_shutdown_requested(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()
    received = []
    core.subscribe("ShutdownRequested", received.append)

    core.shutdown()

    assert len(received) == 1
    assert core.state == SystemState.OFFLINE


def test_module_registry_round_trip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()

    try:
        core.register_module("dummy", {"ok": True})

        assert core.get_module("dummy") == {"ok": True}
    finally:
        core.shutdown()


def test_health_reports_state_and_loaded_services(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    core = Core()
    core.start()

    try:
        core.register_module("dummy", object())
        report = core.health()

        assert report["state"] == "IDLE"
        assert report["services"]["logger"] == "OK"
        assert report["services"]["permissions"] == "OK"
        assert report["modules"]["dummy"] == "OK"
    finally:
        core.shutdown()
