from __future__ import annotations

import math
import time
from collections.abc import Callable, Iterable
from numbers import Real


class ClapUnavailable(Exception):
    """The microphone capture backend could not be started."""


class DoubleClapDetector:
    """Detect two sharp sound peaks in a short interval without storing audio."""

    def __init__(
        self,
        *,
        peak_threshold: float = 0.55,
        min_interval: float = 0.12,
        max_interval: float = 0.8,
        min_rms: float = 0.025,
        crest_factor: float = 2.2,
    ) -> None:
        if not 0.0 < peak_threshold <= 1.0:
            raise ValueError("peak_threshold must be between 0 and 1")
        if min_interval <= 0 or max_interval <= min_interval:
            raise ValueError("clap interval limits are invalid")
        if min_rms <= 0 or crest_factor <= 1:
            raise ValueError("audio sensitivity values are invalid")
        self._peak_threshold = peak_threshold
        self._min_interval = min_interval
        self._max_interval = max_interval
        self._min_rms = min_rms
        self._crest_factor = crest_factor
        self._last_clap: float | None = None

    def process(self, samples: Iterable[object], timestamp: float) -> bool:
        values: list[float] = []
        for frame in samples:
            if isinstance(frame, Real):
                values.append(float(frame))
                continue
            try:
                values.extend(float(value) for value in frame)  # type: ignore[union-attr]
            except TypeError:
                values.append(float(frame))  # type: ignore[arg-type]
        if not values:
            return False

        peak = max(abs(value) for value in values)
        rms = math.sqrt(sum(value * value for value in values) / len(values))
        is_clap = (
            peak >= self._peak_threshold
            and rms >= self._min_rms
            and peak >= rms * self._crest_factor
        )
        if not is_clap:
            return False

        previous = self._last_clap
        self._last_clap = timestamp
        if previous is None:
            return False
        interval = timestamp - previous
        if self._min_interval <= interval <= self._max_interval:
            self._last_clap = None
            return True
        return False


class DoubleClapListener:
    """Opt-in microphone listener that reports double claps to a callback."""

    def __init__(self, on_double_clap: Callable[[], None]) -> None:
        try:
            import sounddevice
        except ImportError as exc:
            raise ClapUnavailable(
                "Double-clap mode requires the sounddevice package."
            ) from exc
        self._sounddevice = sounddevice
        self._on_double_clap = on_double_clap
        self._detector = DoubleClapDetector()
        self._stream = None

    @property
    def running(self) -> bool:
        return self._stream is not None and self._stream.active

    def start(self) -> None:
        if self.running:
            return
        stream = None
        try:
            stream = self._sounddevice.InputStream(
                channels=1,
                samplerate=16000,
                blocksize=512,
                callback=self._on_audio,
            )
            stream.start()
            self._stream = stream
        except Exception as exc:
            self._stream = None
            if stream is not None:
                stream.close()
            raise ClapUnavailable(f"Could not open microphone for clap detection: {exc}") from exc

    def stop(self) -> None:
        stream, self._stream = self._stream, None
        if stream is not None:
            stream.stop()
            stream.close()

    def _on_audio(self, samples, frames, time_info, status) -> None:
        if self._detector.process(samples, time.monotonic()):
            self._on_double_clap()
