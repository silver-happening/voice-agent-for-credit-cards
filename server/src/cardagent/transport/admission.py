"""In-memory concurrency cap and per-IP-hash rate limit.

Addresses are hashed by the caller. This module only sees the hash.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass

WINDOW_SECS = 3600.0


@dataclass(frozen=True, slots=True)
class AdmissionDecision:
    """``error`` is ``rate_limited`` or ``capacity`` when the call is refused."""

    allowed: bool
    error: str | None = None


class AdmissionController:
    """Semaphore of ``MAX_CONCURRENT_CALLS`` plus a sliding hourly window."""

    def __init__(
        self,
        *,
        max_concurrent: int,
        rate_per_hour: int,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._max_concurrent = max_concurrent
        self._rate_per_hour = rate_per_hour
        self._clock = clock or time.monotonic
        self._in_use = 0
        self._hits: dict[str, list[float]] = {}

    @property
    def in_use(self) -> int:
        return self._in_use

    def try_admit(self, ip_hash: str) -> AdmissionDecision:
        """Take a slot, or refuse without waiting in a queue."""
        now = self._clock()
        recent = [stamp for stamp in self._hits.get(ip_hash, []) if now - stamp < WINDOW_SECS]
        if self._rate_per_hour > 0 and len(recent) >= self._rate_per_hour:
            self._hits[ip_hash] = recent
            return AdmissionDecision(False, "rate_limited")
        if self._in_use >= self._max_concurrent:
            if self._rate_per_hour > 0:
                self._hits[ip_hash] = recent
            return AdmissionDecision(False, "capacity")
        if self._rate_per_hour > 0:
            recent.append(now)
            self._hits[ip_hash] = recent
        self._in_use += 1
        return AdmissionDecision(True)

    def release(self) -> None:
        """Return one concurrency slot. Extra releases stay at zero."""
        if self._in_use > 0:
            self._in_use -= 1
