from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import Future
from queue import Queue
from threading import Thread

from voice.stt import STTCancelled, STTProvider, STTTimeout


class STTWorker:
    """Own one STT provider on one dedicated thread.

    Windows SAPI COM objects must be created and used on the same thread. This
    worker therefore creates the provider inside its thread and runs every
    recognition request there. Callers get a Future and can keep their own UI
    event loop responsive while recognition is in progress.
    """

    def __init__(self, provider_factory: Callable[[], STTProvider]) -> None:
        self._provider_factory = provider_factory
        self._requests: Queue[tuple[float, Future[str]] | None] = Queue()
        self._provider: STTProvider | None = None
        self._thread = Thread(target=self._run, name="jarvis-stt", daemon=True)
        self._thread.start()

    def listen_async(self, timeout: float = 10.0) -> Future[str]:
        future: Future[str] = Future()
        self._requests.put((timeout, future))
        return future

    def listen(self, timeout: float = 10.0) -> str:
        """Compatibility with STTProvider for non-interactive callers."""
        return self.listen_async(timeout=timeout).result()

    def shutdown(self) -> None:
        """Cancel the current recognition, then ask the worker to exit."""
        self.cancel_current()
        self._requests.put(None)

    def cancel_current(self) -> bool:
        """Signal cancellation without touching provider-owned COM objects."""
        cancel = getattr(self._provider, "cancel", None)
        if not callable(cancel):
            return False
        cancel()
        return True

    def _run(self) -> None:
        provider: STTProvider | None = None
        while (request := self._requests.get()) is not None:
            timeout, future = request
            if not future.set_running_or_notify_cancel():
                continue
            try:
                if provider is None:
                    provider = self._provider_factory()
                    self._provider = provider
                future.set_result(provider.listen(timeout=timeout))
            except Exception as exc:
                if not future.cancelled():
                    future.set_exception(exc)
                if not isinstance(exc, (STTTimeout, STTCancelled)):
                    # Recreate a provider after device/backend errors. The
                    # next request gets a fresh chance to bind the microphone.
                    provider = None
                    self._provider = None
