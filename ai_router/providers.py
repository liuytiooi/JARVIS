from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any, Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from ai_router.models import AIProviderError


class JsonTransport(Protocol):
    def post(
        self,
        url: str,
        *,
        headers: Mapping[str, str],
        payload: Mapping[str, Any],
        timeout: float,
    ) -> Mapping[str, Any]: ...


class UrllibJsonTransport:
    """Small JSON transport with errors that never include request headers."""

    def post(
        self,
        url: str,
        *,
        headers: Mapping[str, str],
        payload: Mapping[str, Any],
        timeout: float,
    ) -> Mapping[str, Any]:
        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={**headers, "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=timeout) as response:
                body = response.read()
        except HTTPError as exc:
            raise AIProviderError(f"Provider returned HTTP {exc.code}.") from None
        except (URLError, TimeoutError, OSError):
            raise AIProviderError("Provider connection failed or timed out.") from None
        try:
            data = json.loads(body)
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise AIProviderError("Provider returned invalid JSON.") from None
        if not isinstance(data, dict):
            raise AIProviderError("Provider returned an unexpected response.")
        return data


class TextProvider(Protocol):
    name: str
    model: str

    def generate(self, prompt: str, *, role: str) -> str: ...


class OpenAIResponsesProvider:
    name = "openai"

    def __init__(
        self,
        api_key: str,
        model: str,
        transport: JsonTransport | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.model = model
        self._api_key = api_key
        self._transport = transport or UrllibJsonTransport()
        self._timeout = timeout

    def generate(self, prompt: str, *, role: str) -> str:
        data = self._transport.post(
            "https://api.openai.com/v1/responses",
            headers={"Authorization": f"Bearer {self._api_key}"},
            payload={
                "model": self.model,
                "instructions": f"You are JARVIS acting as the {role}.",
                "input": prompt,
            },
            timeout=self._timeout,
        )
        convenience_text = data.get("output_text")
        if isinstance(convenience_text, str) and convenience_text.strip():
            return convenience_text.strip()
        fragments = []
        for item in data.get("output", []):
            if not isinstance(item, dict) or item.get("type") != "message":
                continue
            for block in item.get("content", []):
                if isinstance(block, dict) and block.get("type") == "output_text":
                    text = block.get("text")
                    if isinstance(text, str):
                        fragments.append(text)
        if fragments:
            return "\n".join(fragments).strip()
        raise AIProviderError("OpenAI returned no text.")


class OpenAICompatibleLocalProvider:
    """Local OpenAI-compatible chat completion endpoint (for Ollama/vLLM)."""

    name = "local"

    def __init__(
        self,
        base_url: str,
        model: str,
        transport: JsonTransport | None = None,
        timeout: float = 120.0,
    ) -> None:
        self.model = model
        self._base_url = base_url.rstrip("/")
        self._transport = transport or UrllibJsonTransport()
        self._timeout = timeout

    def generate(self, prompt: str, *, role: str) -> str:
        data = self._transport.post(
            f"{self._base_url}/chat/completions",
            headers={},
            payload={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": f"You are JARVIS acting as the {role}."},
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
            },
            timeout=self._timeout,
        )
        choices = data.get("choices", [])
        if choices and isinstance(choices[0], dict):
            message = choices[0].get("message", {})
            if isinstance(message, dict) and isinstance(message.get("content"), str):
                text = message["content"].strip()
                if text:
                    return text
        raise AIProviderError("Local model returned no text.")


class AnthropicMessagesProvider:
    name = "anthropic"

    def __init__(
        self,
        api_key: str,
        model: str,
        transport: JsonTransport | None = None,
        timeout: float = 30.0,
        max_tokens: int = 2048,
    ) -> None:
        self.model = model
        self._api_key = api_key
        self._transport = transport or UrllibJsonTransport()
        self._timeout = timeout
        self._max_tokens = max_tokens

    def generate(self, prompt: str, *, role: str) -> str:
        data = self._transport.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": self._api_key,
                "anthropic-version": "2026-10-21",
            },
            payload={
                "model": self.model,
                "max_tokens": self._max_tokens,
                "system": f"You are JARVIS acting as the {role}.",
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=self._timeout,
        )
        fragments = [
            block["text"]
            for block in data.get("content", [])
            if isinstance(block, dict)
            and block.get("type") == "text"
            and isinstance(block.get("text"), str)
        ]
        if fragments:
            return "\n".join(fragments).strip()
        raise AIProviderError("Anthropic returned no text.")


class GeminiGenerateContentProvider:
    name = "google"

    def __init__(
        self,
        api_key: str,
        model: str,
        transport: JsonTransport | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.model = model
        self._api_key = api_key
        self._transport = transport or UrllibJsonTransport()
        self._timeout = timeout

    def generate(self, prompt: str, *, role: str) -> str:
        model = quote(self.model, safe="-")
        data = self._transport.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": self._api_key},
            payload={
                "systemInstruction": {
                    "parts": [{"text": f"You are JARVIS acting as the {role}."}]
                },
                "contents": [{"parts": [{"text": prompt}]}],
            },
            timeout=self._timeout,
        )
        fragments = []
        for candidate in data.get("candidates", []):
            if not isinstance(candidate, dict):
                continue
            content = candidate.get("content", {})
            if not isinstance(content, dict):
                continue
            for block in content.get("parts", []):
                if isinstance(block, dict) and isinstance(block.get("text"), str):
                    fragments.append(block["text"])
        if fragments:
            return "\n".join(fragments).strip()
        raise AIProviderError("Google returned no text.")
