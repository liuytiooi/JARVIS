from ai_router.factory import create_router
from ai_router.models import AIRequest


class _FakeConfig:
    def __init__(self, local_url="") -> None:
        self.local_url = local_url

    def get_secret(self, name: str) -> str | None:
        return {
            "OPENAI_API_KEY": "dummy-openai",
            "ANTHROPIC_API_KEY": "dummy-anthropic",
            "GOOGLE_API_KEY": "dummy-google",
        }.get(name)

    def get(self, name: str, default=None):
        if name == "ai_local_base_url":
            return self.local_url
        return default


class _FakeTransport:
    def __init__(self) -> None:
        self.calls = 0

    def post(self, url, *, headers, payload, timeout):
        self.calls += 1
        return {
            "output": [
                {"type": "message", "content": [{"type": "output_text", "text": "stub answer"}]}
            ]
        }


def test_factory_builds_configured_providers_without_network_until_requested():
    transport = _FakeTransport()
    router = create_router(_FakeConfig(), transport_factory=lambda: transport)

    assert transport.calls == 0
    response = router.generate(AIRequest("safe test"))

    assert response.text == "stub answer"
    assert response.provider == "openai"
    assert transport.calls == 1


def test_factory_puts_configured_local_provider_first_and_enables_private_route():
    transport = _FakeTransport()
    router = create_router(_FakeConfig("http://127.0.0.1:11434/v1"), lambda: transport)

    assert router._provider_order[0] == "local"
    assert router._local_provider == "local"
    assert transport.calls == 0
