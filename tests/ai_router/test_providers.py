from collections.abc import Mapping
from typing import Any

from ai_router.providers import (
    AnthropicMessagesProvider,
    GeminiGenerateContentProvider,
    OpenAICompatibleLocalProvider,
    OpenAIResponsesProvider,
)


class _FakeTransport:
    def __init__(self, response: Mapping[str, Any]) -> None:
        self.response = response
        self.calls: list[tuple[str, dict[str, str], dict[str, Any], float]] = []

    def post(self, url, *, headers, payload, timeout):
        self.calls.append((url, dict(headers), dict(payload), timeout))
        return self.response


def test_openai_responses_provider_builds_request_and_extracts_text():
    transport = _FakeTransport(
        {"output": [{"type": "message", "content": [{"type": "output_text", "text": "hello"}]}]}
    )
    provider = OpenAIResponsesProvider("openai-secret", "test-model", transport)

    assert provider.generate("question", role="assistant") == "hello"
    url, headers, payload, _ = transport.calls[0]
    assert url.endswith("/v1/responses")
    assert headers["Authorization"] == "Bearer openai-secret"
    assert payload["input"] == "question"
    assert payload["model"] == "test-model"


def test_anthropic_messages_provider_extracts_text_blocks():
    transport = _FakeTransport(
        {"content": [{"type": "text", "text": "first"}, {"type": "text", "text": "second"}]}
    )
    provider = AnthropicMessagesProvider("anthropic-secret", "claude-test", transport)

    assert provider.generate("question", role="coding") == "first\nsecond"
    _, headers, payload, _ = transport.calls[0]
    assert headers["x-api-key"] == "anthropic-secret"
    assert payload["system"].endswith("coding.")


def test_gemini_provider_uses_api_key_header_and_extracts_candidate():
    transport = _FakeTransport(
        {"candidates": [{"content": {"parts": [{"text": "Gemini answer"}]}}]}
    )
    provider = GeminiGenerateContentProvider("google-secret", "gemini-test", transport)

    assert provider.generate("question", role="assistant") == "Gemini answer"
    url, headers, payload, _ = transport.calls[0]
    assert url.endswith("/models/gemini-test:generateContent")
    assert headers["x-goog-api-key"] == "google-secret"
    assert payload["contents"][0]["parts"][0]["text"] == "question"


def test_local_openai_compatible_provider_sends_chat_completion_without_credentials():
    transport = _FakeTransport(
        {"choices": [{"message": {"content": "local answer"}}]}
    )
    provider = OpenAICompatibleLocalProvider("http://127.0.0.1:11434/v1/", "local-test", transport)

    assert provider.generate("question", role="assistant") == "local answer"
    url, headers, payload, _ = transport.calls[0]
    assert url == "http://127.0.0.1:11434/v1/chat/completions"
    assert headers == {}
    assert payload["model"] == "local-test"
