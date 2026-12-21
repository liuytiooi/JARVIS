from core.events import Event, EventBus, Priority


def test_publish_calls_subscribed_handler():
    bus = EventBus()
    received = []
    bus.subscribe("Ping", received.append)

    bus.publish(Event(type="Ping", payload={"n": 1}))

    assert len(received) == 1
    assert received[0].payload == {"n": 1}


def test_publish_ignores_other_event_types():
    bus = EventBus()
    received = []
    bus.subscribe("Ping", received.append)

    bus.publish(Event(type="Pong"))

    assert received == []


def test_multiple_handlers_all_called_in_order():
    bus = EventBus()
    calls = []
    bus.subscribe("Ping", lambda e: calls.append("a"))
    bus.subscribe("Ping", lambda e: calls.append("b"))

    bus.publish(Event(type="Ping"))

    assert calls == ["a", "b"]


def test_handler_exception_does_not_break_other_handlers():
    bus = EventBus()
    calls = []

    def boom(_event):
        raise RuntimeError("boom")

    bus.subscribe("Ping", boom)
    bus.subscribe("Ping", lambda e: calls.append("ok"))

    bus.publish(Event(type="Ping"))

    assert calls == ["ok"]


def test_unsubscribe_stops_future_delivery():
    bus = EventBus()
    received = []

    def handler(event):
        received.append(event)

    bus.subscribe("Ping", handler)
    bus.unsubscribe("Ping", handler)
    bus.publish(Event(type="Ping"))

    assert received == []


def test_event_has_default_priority_and_id():
    event = Event(type="Ping")

    assert event.priority == Priority.NORMAL
    assert event.id
