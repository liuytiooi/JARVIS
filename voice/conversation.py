from __future__ import annotations

import re
import time
from collections.abc import Callable
from threading import Event, Thread, current_thread

from voice.stt import STTCancelled, STTTimeout
from voice.worker import STTWorker


class VoiceConversation:
    """Wake-word and follow-up conversation loop over the STT worker."""

    def __init__(
        self,
        worker: STTWorker,
        on_request: Callable[[str], None],
        *,
        wake_word: str | None = None,
        wake_words: tuple[str, ...] = ("jarvis", "자비스"),
        listen_timeout: float = 5.0,
        conversation_timeout: float = 30.0,
    ) -> None:
        aliases = tuple(
            alias.casefold().strip()
            for alias in ((wake_word,) if wake_word is not None else ()) + wake_words
            if alias.strip()
        )
        if not aliases:
            raise ValueError("at least one non-empty wake word is required")
        if listen_timeout <= 0 or conversation_timeout <= 0:
            raise ValueError("timeouts must be positive")
        self._worker = worker
        self._on_request = on_request
        self._wake_words = tuple(sorted(set(aliases), key=len, reverse=True))
        self._listen_timeout = listen_timeout
        self._conversation_timeout = conversation_timeout
        self._stop = Event()
        self._thread: Thread | None = None
        self._active = False
        self._error: Exception | None = None
        self._consecutive_failures = 0

    @property
    def active(self) -> bool:
        return self._active

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    @property
    def error(self) -> Exception | None:
        return self._error

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = Thread(target=self._run, name="jarvis-voice-conversation", daemon=True)
        self._thread.start()

    def stop(self, timeout: float | None = None) -> None:
        self._stop.set()
        cancel_current = getattr(self._worker, "cancel_current", None)
        if callable(cancel_current):
            cancel_current()
        if self._thread is not None and self._thread is not current_thread():
            self._thread.join(timeout)

    def _recognize(self, timeout: float) -> str | None:
        future = self._worker.listen_async(timeout=timeout)
        while not self._stop.is_set():
            try:
                result = future.result(timeout=0.1)
                self._consecutive_failures = 0
                self._error = None
                return result
            except TimeoutError:
                continue
            except STTTimeout:
                self._consecutive_failures = 0
                self._error = None
                return None
            except STTCancelled:
                return None
            except Exception as exc:
                self._error = exc
                self._consecutive_failures += 1
                if self._consecutive_failures >= 3:
                    self._stop.set()
                else:
                    self._stop.wait(min(0.25 * self._consecutive_failures, 1.0))
                return None
        future.cancel()
        return None

    def _extract_wake_command(self, text: str) -> str | None:
        """Match an alias at the start, allowing a short spoken greeting."""
        normalized = text.strip()
        if not normalized:
            return None
        prefix = re.match(r"(?:(?:hey|hi|안녕|저기)[\s,!.?]+)", normalized, re.IGNORECASE)
        offset = prefix.end() if prefix else 0
        candidate = normalized[offset:]
        for alias in self._wake_words:
            match = re.match(
                rf"{re.escape(alias)}(?=$|[\s,!.?;:])",
                candidate,
                re.IGNORECASE,
            )
            if match:
                return candidate[match.end():].lstrip(" ,.!?;:")
        return None

    def _run(self) -> None:
        self._active = False
        while not self._stop.is_set():
            text = self._recognize(self._listen_timeout)
            if text is None:
                continue
            normalized = text.strip()
            if not normalized:
                continue
            if not self._active:
                command = self._extract_wake_command(normalized)
                if command is None:
                    continue
                self._active = True
                normalized = command
                if not normalized:
                    continue
            try:
                self._on_request(normalized)
            except Exception as exc:
                self._error = exc
                self._stop.set()
                return
            deadline = time.monotonic() + self._conversation_timeout
            while self._active and not self._stop.is_set() and time.monotonic() < deadline:
                remaining = max(0.1, deadline - time.monotonic())
                text = self._recognize(min(self._listen_timeout, remaining))
                if text is None:
                    continue
                normalized = text.strip()
                if normalized:
                    try:
                        self._on_request(normalized)
                    except Exception as exc:
                        self._error = exc
                        self._stop.set()
                        return
                    deadline = time.monotonic() + self._conversation_timeout
            self._active = False
