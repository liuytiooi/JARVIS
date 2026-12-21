import pytest

from core.permissions import (
    PermissionCategory,
    PermissionDenied,
    PermissionLevel,
    PermissionResult,
    PermissionService,
)


def test_default_level_is_ask_every_time_and_asks():
    service = PermissionService()

    assert service.level_of(PermissionCategory.CAMERA) == PermissionLevel.ASK_EVERY_TIME
    assert service.check(PermissionCategory.CAMERA) == PermissionResult.ASK


def test_denied_level_always_denies():
    service = PermissionService()
    service.grant(PermissionCategory.TERMINAL, PermissionLevel.DENIED)

    assert service.check(PermissionCategory.TERMINAL) == PermissionResult.DENY


def test_deny_and_ask_are_distinct_results():
    service = PermissionService()
    service.grant(PermissionCategory.TERMINAL, PermissionLevel.DENIED)

    denied = service.check(PermissionCategory.TERMINAL)
    asked = service.check(PermissionCategory.CAMERA)  # default level, never granted

    assert denied != asked
    assert denied == PermissionResult.DENY
    assert asked == PermissionResult.ASK


def test_allow_always_persists_across_checks():
    service = PermissionService()
    service.grant(PermissionCategory.FILESYSTEM, PermissionLevel.ALLOW_ALWAYS)

    assert service.check(PermissionCategory.FILESYSTEM) == PermissionResult.ALLOW
    assert service.check(PermissionCategory.FILESYSTEM) == PermissionResult.ALLOW


def test_allow_once_is_consumed_after_first_check():
    service = PermissionService()
    service.grant(PermissionCategory.MICROPHONE, PermissionLevel.ALLOW_ONCE)

    assert service.check(PermissionCategory.MICROPHONE) == PermissionResult.ALLOW
    assert service.check(PermissionCategory.MICROPHONE) == PermissionResult.ASK


def test_require_raises_when_denied():
    service = PermissionService()
    service.grant(PermissionCategory.TERMINAL, PermissionLevel.DENIED)

    with pytest.raises(PermissionDenied):
        service.require(PermissionCategory.TERMINAL)


def test_require_raises_when_only_ask():
    service = PermissionService()

    with pytest.raises(PermissionDenied):
        service.require(PermissionCategory.INTERNET)


def test_require_passes_when_granted():
    service = PermissionService()
    service.grant(PermissionCategory.INTERNET, PermissionLevel.ALLOW_SESSION)

    service.require(PermissionCategory.INTERNET)  # should not raise


def test_revoke_resets_to_default():
    service = PermissionService()
    service.grant(PermissionCategory.CLIPBOARD, PermissionLevel.ALLOW_ALWAYS)

    service.revoke(PermissionCategory.CLIPBOARD)

    assert service.level_of(PermissionCategory.CLIPBOARD) == PermissionLevel.ASK_EVERY_TIME
