from __future__ import annotations

from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor, as_completed
import re

from ai_router.models import (
    AIProviderError,
    AIRequest,
    AIResponse,
    NoProviderAvailable,
    SensitiveRequestBlocked,
)
from ai_router.providers import TextProvider


DEFAULT_PROVIDER_ORDER = ("openai", "anthropic", "google")
DEFAULT_ROLE_PREFERENCES = {
    "assistant": ("openai", "google", "anthropic"),
    "conversation": ("openai", "google", "anthropic"),
    "coding": ("anthropic", "openai", "google"),
    "research": ("google", "anthropic", "openai"),
    "writing": ("anthropic", "openai", "google"),
}


class AIRouter:
    """Role-aware provider selection with fail-closed privacy routing."""

    def __init__(
        self,
        providers: Mapping[str, TextProvider],
        *,
        provider_order: tuple[str, ...] = DEFAULT_PROVIDER_ORDER,
        role_preferences: Mapping[str, tuple[str, ...]] | None = None,
        local_provider: str | None = None,
    ) -> None:
        self._providers = dict(providers)
        self._provider_order = provider_order
        self._role_preferences = dict(role_preferences or DEFAULT_ROLE_PREFERENCES)
        self._local_provider = local_provider

    def generate(self, request: AIRequest) -> AIResponse:
        if request.sensitive:
            if self._local_provider is None or self._local_provider not in self._providers:
                raise SensitiveRequestBlocked(
                    "Sensitive requests need a configured local provider."
                )
            candidates = (self._local_provider,)
            fallback_candidates = ()
        else:
            candidates = self._role_preferences.get(request.role, self._provider_order)
            fallback_candidates = self._provider_order

        failures: list[str] = []
        tried: set[str] = set()
        for name in (*candidates, *fallback_candidates):
            if name in tried or name not in self._providers:
                continue
            tried.add(name)
            provider = self._providers[name]
            try:
                text = provider.generate(request.prompt, role=request.role).strip()
            except AIProviderError:
                failures.append(name)
                continue
            if text:
                return AIResponse(text=text, provider=name, model=provider.model)
            failures.append(name)

        if not tried:
            raise NoProviderAvailable("No AI provider is configured.")
        raise NoProviderAvailable(
            "All configured AI providers failed: " + ", ".join(failures or tried) + "."
        )

    def council(self, prompt: str) -> AIResponse:
        """Collect independent public opinions and synthesize one answer."""
        names = tuple(dict.fromkeys(name for name in self._provider_order if name in self._providers))
        if not names:
            raise NoProviderAvailable("No AI provider is configured.")

        def consult(name: str) -> tuple[str, str]:
            provider = self._providers[name]
            return name, provider.generate(prompt, role="reviewer").strip()

        opinions: dict[str, str] = {}
        with ThreadPoolExecutor(max_workers=len(names)) as pool:
            futures = [pool.submit(consult, name) for name in names]
            for future in as_completed(futures):
                try:
                    name, text = future.result()
                except AIProviderError:
                    continue
                if text:
                    opinions[name] = text
        if not opinions:
            raise NoProviderAvailable("All configured AI providers failed.")

        confidence = self._agreement_score(tuple(opinions.values()))

        synthesis_name = next((name for name in names if name in opinions), None)
        assert synthesis_name is not None
        synthesis_provider = self._providers[synthesis_name]
        if len(opinions) == 1:
            return AIResponse(
                opinions[synthesis_name], synthesis_name, synthesis_provider.model,
                confidence=confidence,
                confidence_basis="single provider; no cross-provider agreement evidence",
            )

        collected = "\n\n".join(f"{name}:\n{text}" for name, text in opinions.items())
        synthesis_prompt = (
            "Synthesize the independent opinions below into one accurate answer. "
            "Resolve disagreements explicitly and do not invent agreement.\n\n"
            f"Question: {prompt}\n\nOpinions:\n{collected}"
        )
        try:
            answer = synthesis_provider.generate(synthesis_prompt, role="assistant").strip()
        except AIProviderError:
            answer = "\n\n".join(f"[{name}] {text}" for name, text in opinions.items())
        if not answer:
            answer = "\n\n".join(f"[{name}] {text}" for name, text in opinions.items())
        return AIResponse(
            answer,
            synthesis_name,
            synthesis_provider.model,
            confidence=confidence,
            confidence_basis="lexical agreement across independent provider responses",
        )

    @staticmethod
    def _agreement_score(responses: tuple[str, ...]) -> float:
        """Conservative lexical agreement estimate, not factual correctness."""
        if len(responses) < 2:
            return 0.0
        token_sets = [set(re.findall(r"[\w'-]+", text.casefold())) for text in responses]
        pair_scores = []
        for index, first in enumerate(token_sets):
            for second in token_sets[index + 1:]:
                union = first | second
                pair_scores.append(len(first & second) / len(union) if union else 0.0)
        return sum(pair_scores) / len(pair_scores) if pair_scores else 0.0
