"""Check each sentence before it is spoken."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from pipecat.frames.frames import (
    Frame,
    InterruptionFrame,
    LLMFullResponseEndFrame,
    LLMFullResponseStartFrame,
    LLMTextFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from cardagent.guardrails.speak import spoken_sentence, take_sentences

Emit = Callable[..., None]
CardId = Callable[[], str | None]


class SentenceGuard(FrameProcessor):
    """Hold model text until a sentence ends, then speak a checked line.

    The greeting and every other frame pass through. A flagged sentence is
    replaced. The check time is reported as ``guard.checked`` when an emitter
    is set. Decisions about which card to discuss stay with Dhwani.
    """

    def __init__(
        self,
        *,
        card_id: CardId,
        emit: Emit | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._card_id = card_id
        self._emit = emit
        self._buffer = ""

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, InterruptionFrame):
            self._buffer = ""
            await self.push_frame(frame, direction)
            return
        if isinstance(frame, LLMFullResponseStartFrame):
            self._buffer = ""
            await self.push_frame(frame, direction)
            return
        if (
            isinstance(frame, LLMTextFrame)
            and direction == FrameDirection.DOWNSTREAM
            and not frame.skip_tts
        ):
            self._buffer += frame.text
            ready, self._buffer = take_sentences(self._buffer)
            for sentence in ready:
                await self._speak(sentence, direction)
            return
        if isinstance(frame, LLMFullResponseEndFrame):
            tail = self._buffer.strip()
            self._buffer = ""
            if tail:
                await self._speak(tail, direction)
            await self.push_frame(frame, direction)
            return
        await self.push_frame(frame, direction)

    async def _speak(self, sentence: str, direction: FrameDirection) -> None:
        started = time.perf_counter()
        spoken, flags = spoken_sentence(sentence, card_id=self._card_id())
        elapsed_ms = (time.perf_counter() - started) * 1000
        if self._emit is not None:
            self._emit(
                "guard.checked",
                latency_ms=elapsed_ms,
                flags=[flag.model_dump(mode="json") for flag in flags],
            )
        if spoken and not spoken.endswith((" ", "\n")):
            spoken = f"{spoken} "
        await self.push_frame(LLMTextFrame(text=spoken), direction)
