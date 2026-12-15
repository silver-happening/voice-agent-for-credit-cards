"""Check each sentence before it is spoken."""

from __future__ import annotations

import re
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

from cardagent.guardrails.speak import FACT_LINES, spoken_sentence, take_sentences

Emit = Callable[..., None]
CardId = Callable[[], str | None]

# The first sentence of a reply is spoken in two parts: the first words as soon
# as that many have arrived, then the rest when the sentence ends. 0 turns it off.
FIRST_CHUNK_WORDS = 6


class SentenceGuard(FrameProcessor):
    """Hold model text until a sentence ends, then speak a checked line.

    The greeting and every other frame pass through. A flagged sentence is
    replaced. The check time is reported as ``guard.checked`` when an emitter
    is set. Decisions about which card to discuss stay with Dhwani.

    The first sentence of a reply is the exception: once ``first_chunk_words``
    words have arrived and that start passes the check on its own, it is spoken
    at once. The whole sentence is still checked when it ends. If that check
    fails, the safe line is spoken after the words already played, because
    spoken words cannot be taken back.
    """

    def __init__(
        self,
        *,
        card_id: CardId,
        emit: Emit | None = None,
        first_chunk_words: int = FIRST_CHUNK_WORDS,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._card_id = card_id
        self._emit = emit
        self._first_chunk_words = first_chunk_words
        self._buffer = ""
        self._head = ""
        self._first_sentence = True
        self._fallbacks: set[str] = set()
        self._fact_used = False
        self._fact_turns = 0

    def _reset(self) -> None:
        self._buffer = ""
        self._head = ""
        self._first_sentence = True
        self._fallbacks = set()
        self._fact_used = False

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, InterruptionFrame):
            self._reset()
            await self.push_frame(frame, direction)
            return
        if isinstance(frame, LLMFullResponseStartFrame):
            self._reset()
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
            await self._release_head(direction)
            return
        if isinstance(frame, LLMFullResponseEndFrame):
            tail = self._buffer.strip()
            self._buffer = ""
            if tail:
                await self._speak(tail, direction)
            self._reset()
            await self.push_frame(frame, direction)
            return
        await self.push_frame(frame, direction)

    async def _release_head(self, direction: FrameDirection) -> None:
        """Speak the first words of the first sentence before it has ended."""
        if self._first_chunk_words <= 0 or not self._first_sentence or self._head:
            return
        words = list(re.finditer(r"\S+\s", self._buffer))
        if len(words) < self._first_chunk_words:
            return
        cut = words[self._first_chunk_words - 1].end()
        head = self._buffer[:cut].strip()
        _, flags = spoken_sentence(head, card_id=self._card_id())
        if flags:
            # Not safe to say on its own. Wait for the whole sentence.
            self._first_sentence = False
            return
        self._head = head
        self._buffer = self._buffer[cut:]
        self._first_sentence = False
        if self._emit is not None:
            self._emit("guard.early_release", words=self._first_chunk_words)
        await self.push_frame(LLMTextFrame(text=f"{head} "), direction)

    async def _speak(self, sentence: str, direction: FrameDirection) -> None:
        started = time.perf_counter()
        head, self._head = self._head, ""
        self._first_sentence = False
        whole = f"{head} {sentence}".strip() if head else sentence
        spoken, flags = spoken_sentence(whole, card_id=self._card_id())
        if head and not flags:
            # The first words were already spoken. Say only what is left.
            spoken = sentence.strip()
        if flags:
            # Several flagged sentences in one reply would each become the same
            # safe line. Say it once per reply, and word it differently on the
            # next reply so a call never hears the same line twice in a row.
            if spoken in FACT_LINES:
                if self._fact_used:
                    spoken = ""
                else:
                    self._fact_used = True
                    spoken = FACT_LINES[self._fact_turns % len(FACT_LINES)]
                    self._fact_turns += 1
            elif spoken in self._fallbacks:
                spoken = ""
            else:
                self._fallbacks.add(spoken)
        elapsed_ms = (time.perf_counter() - started) * 1000
        if self._emit is not None:
            self._emit(
                "guard.checked",
                latency_ms=elapsed_ms,
                flags=[flag.model_dump(mode="json") for flag in flags],
            )
        if not spoken:
            return
        if not spoken.endswith((" ", "\n")):
            spoken = f"{spoken} "
        await self.push_frame(LLMTextFrame(text=spoken), direction)
