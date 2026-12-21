from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AIRequest:
    prompt: str
    role: str = "assistant"
    sensitive: bool = False


@dataclass(frozen=True)
class AIResponse:
    text: str
    provider: str
    model: str
    confidence: float | None = None
    confidence_basis: str | None = None


class AIProviderError(Exception):
    """A provider request failed without exposing credentials or payloads."""


class NoProviderAvailable(AIProviderError):
    """No configured provider can handle the request."""


class SensitiveRequestBlocked(AIProviderError):
    """Sensitive requests cannot be sent to a remote provider."""
