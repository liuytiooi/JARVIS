from __future__ import annotations

import time
from threading import Event
from typing import Any, Callable

import pythoncom
import pywintypes
import win32com.client

from voice.devices import find_matching_token
from voice.stt import STTCancelled, STTTimeout, STTUnavailable
from voice.tts import TTSUnavailable


class _RecoEvents:
    """COM event sink for a SAPI recognition context.

    `win32com.client.DispatchWithEvents` attaches this class's methods to
    the dispatched COM object, so `self` in OnRecognition *is* that object
    -- instance attributes set here (`recognized_text`) are visible to
    whoever holds the dispatch result.
    """

    def OnRecognition(self, StreamNumber, StreamPosition, RecognitionType, Result) -> None:
        result = win32com.client.Dispatch(Result)
        self.recognized_text = result.PhraseInfo.GetText()


def _default_context_factory(device_name: str | None = None) -> Any:
    """Uses SpInprocRecognizer (not SpSharedRecognizer) specifically because
    it supports explicit input-device selection via GetAudioInputs() --
    needed so a specific microphone (e.g. a future webcam's mic) can be
    targeted instead of always using whatever Windows currently considers
    "default". `device_name=None` skips selection entirely and leaves SAPI
    to pick its own default, same as before this device-selection support
    existed."""
    recognizer = win32com.client.Dispatch("SAPI.SpInprocRecognizer")

    if device_name is not None:
        token = find_matching_token(recognizer.GetAudioInputs(), device_name)
        if token is None:
            raise STTUnavailable(f"No audio input device matching {device_name!r} was found.")
        recognizer.AudioInput = token

    context = win32com.client.DispatchWithEvents(recognizer.CreateRecoContext(), _RecoEvents)
    grammar = context.CreateGrammar()
    grammar.DictationSetState(1)
    context.recognized_text = None
    context._grammar = grammar  # keep references alive for the session
    context._recognizer = recognizer
    return context


class WindowsSapiSTT:
    """MVP local STTProvider (DOC-010) via Windows SAPI COM automation --
    just pywin32, no pythonnet/comtypes.

    `context_factory` is injectable so tests can supply a fake COM object
    instead of depending on real hardware / OS microphone permission
    state (confirmed currently denied on this machine -- see CHANGELOG).
    """

    def __init__(
        self,
        device_name: str | None = None,
        context_factory: Callable[[str | None], Any] = _default_context_factory,
    ) -> None:
        try:
            # This may be constructed by STTWorker rather than the main
            # thread. Initialize the COM apartment for whichever thread owns
            # this recognizer before creating any SAPI objects.
            pythoncom.CoInitialize()
            self._context = context_factory(device_name)
            self._cancel_requested = Event()
        except pywintypes.com_error as exc:
            raise STTUnavailable(f"Could not initialize speech recognition: {exc}") from exc

    def listen(self, timeout: float = 10.0) -> str:
        self._context.recognized_text = None
        deadline = time.monotonic() + timeout
        while True:
            pythoncom.PumpWaitingMessages()
            if self._cancel_requested.is_set():
                self._cancel_requested.clear()
                raise STTCancelled("Speech recognition was cancelled.")
            if self._context.recognized_text is not None:
                return self._context.recognized_text
            if time.monotonic() > deadline:
                raise STTTimeout(f"No speech recognized within {timeout}s")
            time.sleep(0.05)

    def cancel(self) -> None:
        """Request cancellation; the COM-owning worker handles the signal."""
        self._cancel_requested.set()


def _default_voice_factory(device_name: str | None = None) -> Any:
    voice = win32com.client.Dispatch("SAPI.SpVoice")

    if device_name is not None:
        token = find_matching_token(voice.GetAudioOutputs(), device_name)
        if token is None:
            raise TTSUnavailable(f"No audio output device matching {device_name!r} was found.")
        voice.AudioOutput = token

    return voice


class WindowsSapiTTS:
    """MVP local TTSProvider (DOC-010) via SAPI.SpVoice -- confirmed
    working directly on this machine (Korean/English voices installed)."""

    def __init__(
        self,
        device_name: str | None = None,
        voice_factory: Callable[[str | None], Any] = _default_voice_factory,
    ) -> None:
        try:
            self._voice = voice_factory(device_name)
        except pywintypes.com_error as exc:
            raise TTSUnavailable(f"Could not initialize speech synthesis: {exc}") from exc
        self._interrupt_requested = Event()

    def speak(self, text: str) -> None:
        self._interrupt_requested.clear()
        # Async mode lets this owning thread poll for an interrupt signal
        # without calling the COM object from the microphone worker thread.
        self._voice.Speak(text, 1)
        while not self._voice.WaitUntilDone(100):
            if self._interrupt_requested.is_set():
                self._voice.Speak("", 2)  # SVSFPurgeBeforeSpeak
                return

    def interrupt(self) -> None:
        self._interrupt_requested.set()
