from __future__ import annotations

from collections import Counter
from hashlib import blake2b


class SmartSuggestionEngine:
    """Suggest a profile after repeated identical non-sensitive commands."""

    _private_prefixes = ("ask private ", "ask public ", "remember ", "recall ")

    def __init__(self, threshold: int = 3) -> None:
        if threshold < 2:
            raise ValueError("threshold must be at least 2")
        self._threshold = threshold
        self._counts: Counter[bytes] = Counter()
        self._suggested: set[bytes] = set()

    def observe(self, command: str) -> str | None:
        normalized = " ".join(command.casefold().split())
        if not normalized or normalized.startswith(self._private_prefixes):
            return None
        fingerprint = blake2b(normalized.encode("utf-8"), digest_size=16).digest()
        self._counts[fingerprint] += 1
        if self._counts[fingerprint] == self._threshold and fingerprint not in self._suggested:
            self._suggested.add(fingerprint)
            return "You have repeated a command. Save it as a workflow profile with 'profile save'."
        return None
