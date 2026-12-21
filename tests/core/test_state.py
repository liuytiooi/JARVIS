from core.events import EventBus
from core.state import StateManager, SystemState


def test_initial_state_is_offline():
    manager = StateManager(EventBus())

    assert manager.state == SystemState.OFFLINE


def test_transition_updates_state():
    manager = StateManager(EventBus())

    manager.transition(SystemState.BOOTING)

    assert manager.state == SystemState.BOOTING


def test_transition_publishes_state_changed_event():
    bus = EventBus()
    manager = StateManager(bus)
    received = []
    bus.subscribe("StateChanged", received.append)

    manager.transition(SystemState.BOOTING)

    assert len(received) == 1
    assert received[0].payload == {"previous": "OFFLINE", "current": "BOOTING"}


def test_transition_to_same_state_is_a_noop():
    bus = EventBus()
    manager = StateManager(bus)
    received = []
    bus.subscribe("StateChanged", received.append)

    manager.transition(SystemState.OFFLINE)

    assert received == []


def test_only_one_state_holds_at_a_time():
    manager = StateManager(EventBus())

    manager.transition(SystemState.BOOTING)
    manager.transition(SystemState.READY)

    assert manager.state == SystemState.READY
