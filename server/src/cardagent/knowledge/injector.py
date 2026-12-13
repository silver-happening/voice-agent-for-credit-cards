"""Insert one transient knowledge note in front of each LLM generation.

The processor sits after the user aggregator. That aggregator does not forward
transcription frames. A finished turn arrives as ``LLMContextUserTurnFrame``,
and the following ``LLMContextFrame`` is what starts the model. The note is
appended before that context frame is pushed. Token streaming is untouched:
assistant audio never passes through here.

The assistant aggregator ends the turn by broadcasting
``LLMContextAssistantTurnFrame`` upstream. This processor sees that frame and
drops the note so the context does not keep it.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, cast

import tiktoken
from pipecat.frames.frames import (
    Frame,
    InterimTranscriptionFrame,
    LLMContextAssistantTurnFrame,
    LLMContextFrame,
    LLMContextUserTurnFrame,
)
from pipecat.processors.aggregators.llm_context import LLMContext, LLMContextMessage
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from cardagent.contracts.retrieval_result_schema import ScoredChunk
from cardagent.knowledge.retriever import Retriever

_TOKEN_BUDGET = 450
# A turn this short ("hello", "haan", "ok") has nothing to look up. Notes for it only
# add tokens, which slows the first word.
_MIN_QUERY_WORDS = 3
_MIN_INTERIM_WORDS = 4
_HEADER = "Knowledge (use only if relevant; never contradict the card fact sheet):"
_ENCODING = tiktoken.get_encoding("cl100k_base")

Emit = Callable[..., None]


@dataclass
class _Pending:
    body: str | None
    chunk_ids: list[str]
    latency_ms: float
    speculative_hit: bool


class RetrievalInjector(FrameProcessor):
    """Fetch chunks for a finished user turn and park them on the context."""

    def __init__(
        self,
        retriever: Retriever,
        *,
        card_id: str | None = None,
        emit: Emit | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._retriever = retriever
        self._card_id = card_id
        self._emit = emit
        self._pending: _Pending | None = None
        self._note: LLMContextMessage | None = None
        self._context: LLMContext | None = None
        retriever.processor = self

    def set_card(self, card_id: str | None) -> None:
        """Prefer notes for the card she has chosen."""
        self._card_id = card_id

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, InterimTranscriptionFrame):
            self._on_interim(frame)
        elif (
            isinstance(frame, LLMContextUserTurnFrame)
            and direction == FrameDirection.DOWNSTREAM
            and not frame.speculation
        ):
            await self._on_user_turn(frame)
        elif (
            isinstance(frame, LLMContextFrame)
            and direction == FrameDirection.DOWNSTREAM
            and not frame.speculation
        ):
            self._apply(frame.context)
        elif isinstance(frame, LLMContextAssistantTurnFrame):
            self._remove_note()
        await self.push_frame(frame, direction)

    def _on_interim(self, frame: InterimTranscriptionFrame) -> None:
        if len(frame.text.split()) < _MIN_INTERIM_WORDS:
            return
        self._retriever.speculate(frame.text)

    async def _on_user_turn(self, frame: LLMContextUserTurnFrame) -> None:
        text = frame.text.strip()
        if len(text.split()) < _MIN_QUERY_WORDS:
            self._pending = None
            return
        if self._card_id:
            result = await self._retriever.retrieve(text, card_ids=[self._card_id])
        else:
            result = await self._retriever.retrieve(text)
        selected = _fit(result.chunks)
        body = _render(selected) if selected else None
        pending = _Pending(
            body=body,
            chunk_ids=[item.chunk.id for item in selected],
            latency_ms=result.latency_ms,
            speculative_hit=result.speculative_hit,
        )
        self._pending = pending
        self._emit_done(pending)

    def _apply(self, context: LLMContext) -> None:
        pending = self._pending
        self._pending = None
        if pending is None:
            return
        self._remove_note()
        if pending.body is None:
            return
        note = cast(LLMContextMessage, {"role": "system", "content": pending.body})
        context.add_message(note)
        self._note = note
        self._context = context

    def _remove_note(self) -> None:
        context = self._context
        note = self._note
        self._note = None
        self._context = None
        if context is None or note is None:
            return
        context.set_messages([message for message in context.messages if message is not note])

    def _emit_done(self, pending: _Pending) -> None:
        if self._emit is None:
            return
        self._emit(
            "retrieval.done",
            chunk_ids=list(pending.chunk_ids),
            latency_ms=pending.latency_ms,
            speculative_hit=pending.speculative_hit,
        )


def attach(retriever: Retriever) -> RetrievalInjector:
    """Build an injector for ``retriever`` and store it on ``retriever.processor``."""
    return RetrievalInjector(retriever)


def _fit(chunks: Sequence[ScoredChunk]) -> list[ScoredChunk]:
    selected = list(chunks)
    while selected and _token_count(_render(selected)) > _TOKEN_BUDGET:
        drop_at = min(range(len(selected)), key=lambda index: (selected[index].score, -index))
        del selected[drop_at]
    return selected


def _render(chunks: Sequence[ScoredChunk]) -> str:
    lines = [_HEADER]
    for number, scored in enumerate(chunks, start=1):
        lines.append(f"[{number}] {scored.chunk.title}: {scored.chunk.text}")
    return "\n".join(lines)


def _token_count(text: str) -> int:
    return len(_ENCODING.encode(text))
