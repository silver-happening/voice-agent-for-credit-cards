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
        # Zero turns the hourly cap off. A positive cap still refuses before a slot is taken.
        if self._rate_per_hour > 0:
            recent = [stamp for stamp in self._hits.get(ip_hash, []) if now - stamp < WINDOW_SECS]
            if len(recent) >= self._rate_per_hour:
                self._hits[ip_hash] = recent
                return AdmissionDecision(False, "rate_limited")
            recent.append(now)
            self._hits[ip_hash] = recent
        # Zero turns the open-call cap off. A positive cap still refuses without queueing.
        if self._max_concurrent > 0 and self._in_use >= self._max_concurrent:
            return AdmissionDecision(False, "capacity")
        self._in_use += 1
        return AdmissionDecision(True)

    def release(self) -> None:
        """Return one concurrency slot. Extra releases stay at zero."""
        if self._in_use > 0:
            self._in_use -= 1
