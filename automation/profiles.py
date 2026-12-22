from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from workflow.models import WorkflowResult


@dataclass(frozen=True)
class WorkflowProfile:
    name: str
    commands: tuple[str, ...]


class AutomationProfiles:
    """Named, session-only sequences of explicit JARVIS workflow commands."""

    _blocked_prefixes = (
        "profile ",
        "remind ",
        "when idle ",
        "on event ",
        "remove event ",
        "remove idle ",
    )

    def __init__(self) -> None:
        self._profiles: dict[str, WorkflowProfile] = {}

    def save(self, name: str, commands: tuple[str, ...]) -> WorkflowProfile:
        clean_name = name.strip()
        if not clean_name or len(clean_name) > 40 or "|" in clean_name:
            raise ValueError("profile name must be 1-40 characters and cannot contain '|'")
        clean_commands = tuple(command.strip() for command in commands if command.strip())
        if not clean_commands or len(clean_commands) > 20:
            raise ValueError("a profile must contain between 1 and 20 commands")
        for command in clean_commands:
            lowered = command.casefold()
            if any(lowered.startswith(prefix) for prefix in self._blocked_prefixes):
                raise ValueError("profiles cannot start or modify other automation profiles")
        profile = WorkflowProfile(clean_name, clean_commands)
        self._profiles[clean_name.casefold()] = profile
        return profile

    def list_profiles(self) -> tuple[WorkflowProfile, ...]:
        return tuple(sorted(self._profiles.values(), key=lambda profile: profile.name.casefold()))

    def delete(self, name: str) -> bool:
        return self._profiles.pop(name.strip().casefold(), None) is not None

    def run(
        self,
        name: str,
        runner: Callable[[str], WorkflowResult],
    ) -> tuple[WorkflowResult, ...]:
        profile = self._profiles.get(name.strip().casefold())
        if profile is None:
            raise KeyError(name)
        results: list[WorkflowResult] = []
        for command in profile.commands:
            result = runner(command)
            results.append(result)
            if result.error is not None:
                break
        return tuple(results)
