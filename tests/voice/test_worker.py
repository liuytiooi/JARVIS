from threading import Event, get_ident
import time

from voice.stt import STTCancelled
from voice.worker import STTWorker


class _ThreadBoundSTT:
    def __init__(self) -> None:
        self.created_on = get_ident()
        self.called_on: int | None = None
        self.called = Event()

    def listen(self, timeout: float = 10.0) -> str:
        self.called_on = get_ident()
        self.called.set()
        return f"heard after {timeout}s"


class _CancellableSTT:
    def __init__(self) -> None:
        self.started = Event()
        self.cancelled = Event()

    def listen(self, timeout: float = 10.0) -> str:
        self.started.set()
        if self.cancelled.wait(timeout):
            raise STTCancelled("cancelled")
        return "finished"

    def cancel(self) -> None:
        self.cancelled.set()


def test_worker_creates_and_calls_provider_on_its_own_thread():
    created: list[_ThreadBoundSTT] = []

    def factory() -> _ThreadBoundSTT:
        provider = _ThreadBoundSTT()
        created.append(provider)
        return provider

    worker = STTWorker(factory)
    try:
        assert worker.listen_async(timeout=3.0).result(timeout=1.0) == "heard after 3.0s"
        provider = created[0]
        assert provider.called.wait(timeout=1.0)
        assert provider.created_on == provider.called_on
        assert provider.called_on != get_ident()
    finally:
        worker.shutdown()


def test_worker_surfaces_provider_startup_failure():
    def factory():
        raise RuntimeError("microphone unavailable")

    worker = STTWorker(factory)
    try:
        future = worker.listen_async()
        try:
            future.result(timeout=1.0)
        except RuntimeError as exc:
            assert str(exc) == "microphone unavailable"
        else:
            raise AssertionError("provider initialization failure was not surfaced")
    finally:
        worker.shutdown()


def test_worker_cancels_current_request_through_provider_signal():
    provider = _CancellableSTT()
    worker = STTWorker(lambda: provider)
    try:
        future = worker.listen_async(timeout=10.0)
        assert provider.started.wait(timeout=1.0)
        assert worker.cancel_current()
        try:
            future.result(timeout=1.0)
        except STTCancelled:
            pass
        else:
            raise AssertionError("active recognition was not cancelled")
    finally:
        worker.shutdown()


def test_worker_recreates_provider_after_a_backend_failure():
    calls = 0

    class _FailsOnce:
        def listen(self, timeout: float = 10.0) -> str:
            raise RuntimeError("device was disconnected")

    class _Recovered:
        def listen(self, timeout: float = 10.0) -> str:
            return "ready again"

    def factory():
        nonlocal calls
        calls += 1
        return _FailsOnce() if calls == 1 else _Recovered()

    worker = STTWorker(factory)
    try:
        failed = worker.listen_async()
        try:
            failed.result(timeout=1.0)
        except RuntimeError as exc:
            assert "disconnected" in str(exc)
        else:
            raise AssertionError("backend error should be surfaced")
        assert worker.listen_async().result(timeout=1.0) == "ready again"
        assert calls == 2
    finally:
        worker.shutdown()
