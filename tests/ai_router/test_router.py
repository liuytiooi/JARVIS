import pytest

from ai_router.models import AIProviderError, AIRequest, NoProviderAvailable, SensitiveRequestBlocked
from ai_router.router import AIRouter


class _Provider:
    def __init__(self, name: str, result: str = "answer", fail: bool = False) -> None:
        self.name = name
        self.model = f"{name}-test-model"
        self.result = result
        self.fail = fail
        self.calls: list[tuple[str, str]] = []

    def generate(self, prompt: str, *, role: str) -> str:
        self.calls.append((prompt, role))
        if self.fail:
            raise AIProviderError("provider failed")
        return self.result


def test_role_preference_selects_first_available_provider():
    google = _Provider("google", "research answer")
    anthropic = _Provider("anthropic")
    router = AIRouter(
        {"google": google, "anthropic": anthropic},
        role_preferences={"research": ("google", "anthropic")},
    )

    result = router.generate(AIRequest("Find a source", role="research"))

    assert result.text == "research answer"
    assert result.provider == "google"
    assert anthropic.calls == []


def test_provider_failure_falls_back_without_losing_request():
    openai = _Provider("openai", fail=True)
    google = _Provider("google", "fallback")
    router = AIRouter(
        {"openai": openai, "google": google},
        provider_order=("openai", "google"),
    )

    result = router.generate(AIRequest("hello"))

    assert result.provider == "google"
    assert google.calls == [("hello", "assistant")]


def test_sensitive_request_never_falls_back_to_remote():
    local = _Provider("local", fail=True)
    remote = _Provider("openai", "must not be sent")
    router = AIRouter(
        {"local": local, "openai": remote},
        provider_order=("openai",),
        local_provider="local",
    )

    with pytest.raises(NoProviderAvailable):
        router.generate(AIRequest("private text", sensitive=True))
    assert local.calls == [("private text", "assistant")]
    assert remote.calls == []


def test_sensitive_request_is_blocked_when_no_local_provider_exists():
    router = AIRouter({"openai": _Provider("openai")})

    with pytest.raises(SensitiveRequestBlocked):
        router.generate(AIRequest("private text", sensitive=True))


def test_council_collects_provider_opinions_and_synthesizes():
    openai = _Provider("openai", "alpha view")
    google = _Provider("google", "beta view")
    router = AIRouter({"openai": openai, "google": google}, provider_order=("openai", "google"))

    result = router.council("compare the approaches")

    assert result.text == "alpha view"
    assert openai.calls[0] == ("compare the approaches", "reviewer")
    assert google.calls[0] == ("compare the approaches", "reviewer")
    assert openai.calls[1][1] == "assistant"
    assert "alpha view" in openai.calls[1][0]
    assert "beta view" in openai.calls[1][0]
    assert result.confidence is not None
    assert result.confidence_basis == "lexical agreement across independent provider responses"


def test_council_agreement_score_is_higher_for_matching_answers():
    matching = AIRouter._agreement_score(("shared core idea", "shared core idea"))
    differing = AIRouter._agreement_score(("shared core idea", "unrelated response"))

    assert matching == 1.0
    assert 0.0 <= differing < matching
