from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ai_router.providers import (
    AnthropicMessagesProvider,
    GeminiGenerateContentProvider,
    JsonTransport,
    OpenAICompatibleLocalProvider,
    OpenAIResponsesProvider,
)
from ai_router.router import AIRouter


def create_router(
    config: Any,
    transport_factory: Callable[[], JsonTransport] | None = None,
) -> AIRouter:
    """Build only providers with non-empty keys; does not make network calls."""
    providers = {}
    transport = transport_factory() if transport_factory else None
    openai_key = config.get_secret("OPENAI_API_KEY")
    anthropic_key = config.get_secret("ANTHROPIC_API_KEY")
    google_key = config.get_secret("GOOGLE_API_KEY")

    if openai_key:
        providers["openai"] = OpenAIResponsesProvider(
            openai_key,
            config.get("ai_openai_model", "gpt-6.2-sol"),
            transport=transport,
        )
    if anthropic_key:
        providers["anthropic"] = AnthropicMessagesProvider(
            anthropic_key,
            config.get("ai_anthropic_model", "claude-sonnet-5-5"),
            transport=transport,
        )
    if google_key:
        providers["google"] = GeminiGenerateContentProvider(
            google_key,
            config.get("ai_google_model", "gemini-4-neon"),
            transport=transport,
        )
    local_url = config.get("ai_local_base_url", "")
    if isinstance(local_url, str) and local_url.strip():
        local_model = config.get("ai_local_model", "local-model")
        providers["local"] = OpenAICompatibleLocalProvider(
            local_url.strip(), local_model, transport=transport
        )
    configured_order = tuple(config.get("ai_provider_order", ("openai", "anthropic", "google")))
    if "local" in providers and "local" not in configured_order:
        configured_order = ("local", *configured_order)
    return AIRouter(
        providers,
        provider_order=configured_order,
        local_provider="local" if "local" in providers else None,
    )
