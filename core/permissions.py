from __future__ import annotations

from enum import Enum


class PermissionLevel(Enum):
    """DOC-014 permission levels."""

    DENIED = "DENIED"
    ASK_EVERY_TIME = "ASK_EVERY_TIME"
    ALLOW_ONCE = "ALLOW_ONCE"
    ALLOW_SESSION = "ALLOW_SESSION"
    ALLOW_ALWAYS = "ALLOW_ALWAYS"


class PermissionCategory(Enum):
    """A starting subset of DOC-014's permission categories -- extended as
    the modules that need them (Vision, Voice, Plugins, ...) land."""

    FILESYSTEM = "filesystem"
    DESKTOP = "desktop"
    CLIPBOARD = "clipboard"
    CAMERA = "camera"
    MICROPHONE = "microphone"
    INTERNET = "internet"
    TERMINAL = "terminal"
    NOTIFICATIONS = "notifications"
    AUTOMATION = "automation"
    AI_PROVIDERS = "ai_providers"


class PermissionResult(Enum):
    """What `check()` actually found, kept distinct from a bare bool so
    "denied" and "needs a prompt" never collapse into the same `False`."""

    ALLOW = "ALLOW"
    DENY = "DENY"
    ASK = "ASK"


class PermissionDenied(Exception):
    """Raised when a privileged action is attempted without permission."""


class PermissionService:
    """Core-internal permission gate.

    Per the v0.0.2 Security amendment, this lives inside Core (DOC-003's
    Service Registry) rather than as an independent layer above the
    Workflow Engine. Workflow Engine and Tool Manager call into it before
    any privileged action.

    In-memory for this slice; persistence moves to SQLite once the Memory
    step lands.
    """

    def __init__(self) -> None:
        self._levels: dict[PermissionCategory, PermissionLevel] = {}

    def grant(self, category: PermissionCategory, level: PermissionLevel) -> None:
        self._levels[category] = level

    def revoke(self, category: PermissionCategory) -> None:
        self._levels.pop(category, None)

    def level_of(self, category: PermissionCategory) -> PermissionLevel:
        return self._levels.get(category, PermissionLevel.ASK_EVERY_TIME)

    def check(self, category: PermissionCategory) -> PermissionResult:
        level = self.level_of(category)

        if level == PermissionLevel.ALLOW_ALWAYS:
            return PermissionResult.ALLOW
        if level == PermissionLevel.ALLOW_SESSION:
            return PermissionResult.ALLOW
        if level == PermissionLevel.ALLOW_ONCE:
            self._levels.pop(category, None)  # consumed
            return PermissionResult.ALLOW
        if level == PermissionLevel.DENIED:
            return PermissionResult.DENY

        # ASK_EVERY_TIME: nobody has answered the prompt yet, and there is
        # no prompting UI in this slice. This is distinct from DENY -- a
        # future caller (Workflow Engine) can tell the two apart and decide
        # whether to surface a prompt instead of just failing.
        return PermissionResult.ASK

    def require(self, category: PermissionCategory) -> None:
        result = self.check(category)
        if result != PermissionResult.ALLOW:
            raise PermissionDenied(
                f"Permission not granted for category: {category.value} ({result.value})"
            )
