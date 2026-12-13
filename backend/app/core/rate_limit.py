"""Bounded, in-memory fixed-window rate limiting.

This is intentionally single-process state: counters reset on restart and are
not shared between workers or application instances. Distributed rate limiting
is outside the initial deployment scope.
"""

import math
import threading
import time
from collections import OrderedDict
from collections.abc import Callable, Hashable
from dataclasses import dataclass


@dataclass
class _Window:
    started: float
    count: int


class FixedWindowRateLimiter:
    """Thread-safe fixed-window counter with bounded storage."""

    def __init__(self, max_keys: int = 10_000, clock: Callable[[], float] = time.monotonic) -> None:
        if max_keys <= 0:
            raise ValueError("max_keys must be positive")
        self._max_keys = max_keys
        self._clock = clock
        self._windows: OrderedDict[tuple[Hashable, ...], _Window] = OrderedDict()
        self._lock = threading.Lock()

    @property
    def size(self) -> int:
        with self._lock:
            return len(self._windows)

    def retry_after(
        self, key: tuple[Hashable, ...], *, limit: int, window_seconds: int
    ) -> int | None:
        """Return Retry-After seconds if the key is currently limited, without counting."""
        if limit <= 0 or window_seconds <= 0:
            return None
        now = self._clock()
        with self._lock:
            window = self._windows.get(key)
            if window is None or now - window.started >= window_seconds:
                return None
            if window.count < limit:
                return None
            return max(1, math.ceil(window_seconds - (now - window.started)))

    def hit(self, key: tuple[Hashable, ...], *, limit: int, window_seconds: int) -> int | None:
        """Count one attempt; return Retry-After seconds when the limit is exceeded."""
        if limit <= 0 or window_seconds <= 0:
            return None
        now = self._clock()
        with self._lock:
            window = self._windows.get(key)
            if window is not None and now - window.started >= window_seconds:
                del self._windows[key]
                window = None
            if window is None:
                self._windows[key] = _Window(now, 1)
                self._prune()
                return None
            if window.count >= limit:
                return max(1, math.ceil(window_seconds - (now - window.started)))
            window.count += 1
            return None

    def _prune(self) -> None:
        while len(self._windows) > self._max_keys:
            self._windows.popitem(last=False)
