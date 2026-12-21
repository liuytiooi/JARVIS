import pytest

from core.registry import ModuleRegistry, ServiceRegistry


def test_service_registry_unregister_removes_service():
    registry = ServiceRegistry()
    registry.register("logger", object())

    registry.unregister("logger")

    assert registry.has("logger") is False


def test_service_registry_unregister_missing_is_a_noop():
    registry = ServiceRegistry()

    registry.unregister("does-not-exist")  # should not raise


def test_service_registry_register_allows_replacement():
    registry = ServiceRegistry()
    registry.register("logger", "first")
    registry.register("logger", "second")

    assert registry.get("logger") == "second"


def test_module_registry_has_reflects_registration():
    registry = ModuleRegistry()

    assert registry.has("memory") is False
    registry.register("memory", object())
    assert registry.has("memory") is True


def test_module_registry_unregister_removes_module():
    registry = ModuleRegistry()
    registry.register("memory", object())

    registry.unregister("memory")

    assert registry.has("memory") is False


def test_module_registry_rejects_duplicate_registration():
    registry = ModuleRegistry()
    registry.register("memory", object())

    with pytest.raises(ValueError):
        registry.register("memory", object())
