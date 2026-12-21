from concurrent.futures import Future
from queue import Queue
from threading import Event

from voice.conversation import VoiceConversation


class _ScriptedWorker:
    def __init__(self, utterances: list[str]) -> None:
        self._utterances = Queue[str | None]()
        for utterance in utterances:
            self._utterances.put(utterance)
        self._utterances.put(None)
        self.pending: Future[str] | None = None

    def listen_async(self, timeout: float = 10.0) -> Future[str]:
        future: Future[str] = Future()
        utterance = self._utterances.get()
        if utterance is None:
            self.pending = future
        else:
            future.set_result(utterance)
        return future


def test_wake_word_dispatches_command_and_follow_up():
    worker = _ScriptedWorker(["noise", "Jarvis, open editor", "show today's tasks"])
    requests: list[str] = []
    received = Event()

    def on_request(text: str) -> None:
        requests.append(text)
        if len(requests) == 2:
            received.set()

    conversation = VoiceConversation(worker, on_request, conversation_timeout=30.0)
    conversation.start()
    try:
        assert received.wait(timeout=1.0)
        assert requests == ["open editor", "show today's tasks"]
    finally:
        conversation.stop(timeout=1.0)


def test_empty_wake_phrase_is_rejected():
    worker = _ScriptedWorker([])
    try:
        VoiceConversation(worker, lambda text: None, wake_words=())
    except ValueError as exc:
        assert "wake word" in str(exc)
    else:
        raise AssertionError("empty wake phrase should be rejected")


def test_wake_aliases_require_a_word_boundary_at_the_start():
    conversation = VoiceConversation(_ScriptedWorker([]), lambda text: None)

    assert conversation._extract_wake_command("Jarvis, open editor") == "open editor"
    assert conversation._extract_wake_command("Hey Jarvis: open editor") == "open editor"
    assert conversation._extract_wake_command("자비스, 창 열어") == "창 열어"
    assert conversation._extract_wake_command("Jarvisian, open editor") is None
    assert conversation._extract_wake_command("please ask Jarvis to open editor") is None


def test_provider_failure_stops_conversation_and_is_exposed():
    class _FailingWorker:
        def listen_async(self, timeout: float = 10.0) -> Future[str]:
            future: Future[str] = Future()
            future.set_exception(RuntimeError("recognizer failed"))
            return future

    conversation = VoiceConversation(_FailingWorker(), lambda text: None)
    conversation.start()
    conversation._thread.join(timeout=1.0)

    assert not conversation.running
    assert isinstance(conversation.error, RuntimeError)


def test_conversation_recovers_after_a_transient_provider_failure():
    class _RecoveringWorker:
        def __init__(self) -> None:
            self.responses: Queue[str | Exception | None] = Queue()
            self.responses.put(RuntimeError("device reconnecting"))
            self.responses.put("Jarvis, continue")
            self.responses.put(None)

        def listen_async(self, timeout: float = 10.0) -> Future[str]:
            future: Future[str] = Future()
            response = self.responses.get()
            if isinstance(response, Exception):
                future.set_exception(response)
            elif response is not None:
                future.set_result(response)
            return future

    received = Event()
    requests: list[str] = []

    def on_request(text: str) -> None:
        requests.append(text)
        received.set()

    conversation = VoiceConversation(_RecoveringWorker(), on_request)
    conversation.start()
    try:
        assert received.wait(timeout=2.0)
        assert requests == ["continue"]
        assert conversation.error is None
    finally:
        conversation.stop(timeout=1.0)
