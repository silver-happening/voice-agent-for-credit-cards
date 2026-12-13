"""Idle prompt, idle hangup, and the max-call wrap-up.

Silence accumulates only while nobody is speaking and Dhwani is not working on a
reply. Time spent listening to the caller, and time spent preparing an answer
after they finish (up to ``REPLY_GRACE_SECS``), never count as silence, so a
question is not followed by "I'll end the call". Half of
``IDLE_TIMEOUT_SECS`` (15 seconds at the default of 30) prompts once. The
full timeout ends the call. ``MAX_CALL_SECONDS`` speaks a wrap-up 30 seconds
before the limit, then ends the call.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable
from enum import StrEnum

from cardagent.config import IDLE_PROMPT_FRACTION, WRAP_UP_BEFORE_LIMIT_SECS


class LifecycleAction(StrEnum):
    prompt = "prompt"
    wrap_up = "wrap_up"
    end_idle = "end_idle"
    end_max = "end_max"


# How long a reply may take before the wait is treated as silence again.
REPLY_GRACE_SECS = 25.0

IDLE_PROMPT = "Hello? Kya aap abhi line par hain? Main yahin hoon."
IDLE_GOODBYE = (
    "Lagta hai aap busy hain, toh main abhi call rakhti hoon. "
    "Aap jab chahein wapas call kar sakte hain."
)
WRAP_UP = (
    "Hamare paas thoda hi time bacha hai. "
    "Kya main kisi card ke baare mein aur bataun, ya callback schedule karun?"
)
MAX_GOODBYE = "Call ki time limit poori ho gayi hai. Dhanyavaad, phir milte hain."


class CallLifecycle:
    """Decides the next lifecycle line from a clock. Tests advance the clock."""

    def __init__(
        self,
        *,
        idle_timeout_secs: float,
        max_call_seconds: float,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._idle_timeout = idle_timeout_secs
        self._max_call = max_call_seconds
        self._clock = clock or time.monotonic
        self._started = self._clock()
        self._last_tick = self._started
        self._silent_for = 0.0
        self._bot_talking = False
        self._user_speaking = False
        self._awaiting_since: float | None = None
        self._prompted = False
        self._wrapped = False
        self._ended = False
        self.end_reason: str | None = None

    def note_user_activity(self) -> None:
        """The caller spoke. Silence and the one-time prompt both reset."""
        self._silent_for = 0.0
        self._prompted = False
        self._last_tick = self._clock()

    def note_user_speaking(self) -> None:
        """The caller started talking. Nothing counts as silence until they stop."""
        self._flush_silence()
        self._user_speaking = True
        self._silent_for = 0.0
        self._prompted = False

    def note_user_turn_ended(self) -> None:
        """The caller finished. Dhwani is now working on the reply."""
        self._flush_silence()
        self._user_speaking = False
        self._silent_for = 0.0
        self._prompted = False
        self._awaiting_since = self._clock()

    def note_bot_audio(self) -> None:
        """Playback is in progress, so silence does not accumulate."""
        self._flush_silence()
        self._bot_talking = True
        self._awaiting_since = None

    def note_bot_stopped(self) -> None:
        self._flush_silence()
        self._bot_talking = False

    def tick(self) -> LifecycleAction | None:
        """Return the action due at the current clock, or None."""
        if self._ended:
            return None
        now = self._clock()
        elapsed = now - self._started
        if elapsed >= self._max_call:
            self._ended = True
            self.end_reason = "timeout"
            return LifecycleAction.end_max
        action: LifecycleAction | None = None
        if (
            not self._wrapped
            and self._max_call > WRAP_UP_BEFORE_LIMIT_SECS
            and elapsed >= self._max_call - WRAP_UP_BEFORE_LIMIT_SECS
        ):
            self._wrapped = True
            action = LifecycleAction.wrap_up
        self._flush_silence()
        if self._silent_for >= self._idle_timeout:
            self._ended = True
            self.end_reason = "idle"
            return LifecycleAction.end_idle
        if action is not None:
            return action
        prompt_at = self._idle_timeout * IDLE_PROMPT_FRACTION
        if self._silent_for >= prompt_at and not self._prompted:
            self._prompted = True
            return LifecycleAction.prompt
        return None

    def advance(self, seconds: float) -> LifecycleAction | None:
        """Move a manual clock forward. The clock must be a list-like cell.

        Tests pass a ``ManualClock``. Production uses ``tick`` from ``watch``.
        """
        if not isinstance(self._clock, ManualClock):
            raise TypeError("advance() is for a ManualClock")
        self._clock.advance(seconds)
        return self.tick()

    async def watch(self, speak: Callable[[LifecycleAction], Awaitable[None]]) -> None:
        """Poll twice a second and speak the action that is due."""
        while not self._ended:
            await asyncio.sleep(0.5)
            action = self.tick()
            if action is not None:
                await speak(action)

    def _flush_silence(self) -> None:
        now = self._clock()
        if not (self._bot_talking or self._user_speaking or self._working_on_reply(now)):
            self._silent_for += max(0.0, now - self._last_tick)
        self._last_tick = now

    def _working_on_reply(self, now: float) -> bool:
        since = self._awaiting_since
        return since is not None and now - since < REPLY_GRACE_SECS


class ManualClock:
    """A clock tests move with ``advance``."""

    def __init__(self, start: float = 0.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds
