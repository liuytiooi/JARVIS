from __future__ import annotations


class DistractionDetector:
    """Flag configured window-title keywords during an active focus session."""

    def __init__(self, keywords: tuple[str, ...]) -> None:
        self._keywords = tuple(keyword.casefold().strip() for keyword in keywords if keyword.strip())
        self._last_title: str | None = None
        self._alerted = False

    def check(self, title: str | None, *, focus_active: bool) -> str | None:
        if title != self._last_title:
            self._last_title = title
            self._alerted = False
        if not focus_active:
            self._alerted = False
            return None
        if self._alerted or title is None:
            return None
        normalized = title.casefold()
        keyword = next((item for item in self._keywords if item in normalized), None)
        if keyword is None:
            return None
        self._alerted = True
        return keyword
