"""Retrieval notes are visible to the LLM for one turn, then removed."""

from __future__ import annotations

from typing import Any

import tiktoken
from pipecat.frames.frames import (
    Frame,
    InterimTranscriptionFrame,
    LLMContextAssistantTurnFrame,
    LLMContextFrame,
    LLMContextUserTurnFrame,
)
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from cardagent.contracts.kb_chunk_schema import KBChunk
from cardagent.contracts.retrieval_result_schema import RetrievalResult, ScoredChunk
from cardagent.knowledge.injector import RetrievalInjector, attach

_ENCODING = tiktoken.get_encoding("cl100k_base")


class FakeRetriever:
    """Records retrieve and speculate calls. Does not load an embedding model."""

    def __init__(
        self,
        chunks: list[ScoredChunk],
        *,
        latency_ms: float = 12.5,
        speculative_hit: bool = False,
    ) -> None:
        self.processor: Any = None
        self.chunks = chunks
        self.latency_ms = latency_ms
        self.speculative_hit = speculative_hit
        self.retrieved: list[tuple[str, dict[str, Any]]] = []
        self.speculated: list[str] = []

    async def retrieve(self, query: str, **kwargs: Any) -> RetrievalResult:
        self.retrieved.append((query, kwargs))
        return RetrievalResult(
            chunks=list(self.chunks),
            latency_ms=self.latency_ms,
            speculative_hit=self.speculative_hit,
        )

    def speculate(self, interim_text: str) -> None:
        self.speculated.append(interim_text)


class SnapshotLLM(FrameProcessor):
    """Copies the context messages when generation is requested."""

    def __init__(self) -> None:
        super().__init__(enable_direct_mode=True)
        self.snapshots: list[list[Any]] = []

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMContextFrame):
            self.snapshots.append(list(frame.context.messages))
        await self.push_frame(frame, direction)


def _chunk(chunk_id: str, title: str, text: str) -> KBChunk:
    return KBChunk.model_validate(
        {
            "id": chunk_id,
            "text": text,
            "type": "faq",
            "topic": "fees",
            "card_ids": [],
            "source_path": "data/kb/faq/fees-and-charges.md",
            "title": title,
        }
    )


def _scored(chunk: KBChunk, score: float) -> ScoredChunk:
    return ScoredChunk(chunk=chunk, score=score)


def _context() -> LLMContext:
    return LLMContext(messages=[{"role": "system", "content": "You are Dhwani."}])


def _notes(messages: list[Any]) -> list[str]:
    found: list[str] = []
    for message in messages:
        if not isinstance(message, dict) or message.get("role") != "system":
            continue
        content = message.get("content")
        if isinstance(content, str) and content.startswith("Knowledge ("):
            found.append(content)
    return found


def _injector(
    retriever: FakeRetriever,
    *,
    card_id: str | None = None,
    emit: Any = None,
) -> tuple[RetrievalInjector, SnapshotLLM]:
    injector = RetrievalInjector(
        retriever,  # type: ignore[arg-type]
        card_id=card_id,
        emit=emit,
        enable_direct_mode=True,
    )
    llm = SnapshotLLM()
    injector.link(llm)
    return injector, llm


async def _push_turn(injector: RetrievalInjector, context: LLMContext, text: str) -> None:
    context.add_message({"role": "user", "content": text})
    await injector.queue_frame(LLMContextUserTurnFrame(text=text, timestamp="t-user"))
    await injector.queue_frame(LLMContextFrame(context=context))


async def test_final_turn_adds_note_then_assistant_turn_removes_it() -> None:
    chunk = _chunk(
        "faq-annual-fee",
        "Annual fee",
        "The annual fee is four hundred ninety nine rupees.",
    )
    retriever = FakeRetriever([_scored(chunk, 0.91)], speculative_hit=True)
    events: list[tuple[str, dict[str, Any]]] = []

    def emit(name: str, **payload: Any) -> None:
        events.append((name, payload))

    context = _context()
    injector, llm = _injector(retriever, card_id="hdfc-millennia", emit=emit)
    text = "What is the annual fee?"
    await _push_turn(injector, context, text)

    assert retriever.retrieved == [(text, {"card_ids": ["hdfc-millennia"]})]
    assert retriever.speculated == []
    assert llm.snapshots
    note = _notes(llm.snapshots[0])
    assert note == [
        "Knowledge (use only if relevant; never contradict the card fact sheet):\n"
        "[1] Annual fee: The annual fee is four hundred ninety nine rupees."
    ]
    assert _notes(context.messages) == note
    assert events == [
        (
            "retrieval.done",
            {
                "chunk_ids": ["faq-annual-fee"],
                "latency_ms": 12.5,
                "speculative_hit": True,
            },
        )
    ]

    context.add_message({"role": "assistant", "content": "The annual fee is four ninety nine."})
    await injector.queue_frame(
        LLMContextAssistantTurnFrame(
            text="The annual fee is four ninety nine.",
            timestamp="t-assistant",
        ),
        FrameDirection.UPSTREAM,
    )

    assert _notes(context.messages) == []
    assert _notes(llm.snapshots[0]) == note
    contents = [message.get("content") for message in context.messages if isinstance(message, dict)]
    assert contents == [
        "You are Dhwani.",
        "What is the annual fee?",
        "The annual fee is four ninety nine.",
    ]


async def test_interim_transcript_speculates_without_a_context_message() -> None:
    retriever = FakeRetriever([])
    context = _context()
    injector, llm = _injector(retriever)
    await injector.queue_frame(
        InterimTranscriptionFrame(text="what is the", user_id="visitor", timestamp="t0")
    )
    await injector.queue_frame(
        InterimTranscriptionFrame(text="what is the fee", user_id="visitor", timestamp="t1")
    )

    assert retriever.speculated == ["what is the fee"]
    assert retriever.retrieved == []
    assert llm.snapshots == []
    assert _notes(context.messages) == []
    assert len(context.messages) == 1


async def test_no_chunks_adds_no_system_message() -> None:
    retriever = FakeRetriever([], latency_ms=3.0, speculative_hit=False)
    events: list[tuple[str, dict[str, Any]]] = []
    context = _context()
    injector, llm = _injector(
        retriever,
        emit=lambda name, **payload: events.append((name, payload)),
    )
    await _push_turn(injector, context, "Hello there friend")

    assert llm.snapshots
    assert _notes(llm.snapshots[0]) == []
    assert _notes(context.messages) == []
    assert retriever.retrieved == [("Hello there friend", {})]
    assert events == [
        (
            "retrieval.done",
            {"chunk_ids": [], "latency_ms": 3.0, "speculative_hit": False},
        )
    ]


def test_attach_sets_retriever_processor() -> None:
    retriever = FakeRetriever([])
    assert retriever.processor is None
    injector = attach(retriever)  # type: ignore[arg-type]
    assert retriever.processor is injector
    assert isinstance(injector, RetrievalInjector)


async def test_injected_text_over_700_tokens_drops_lowest_score() -> None:
    dropped = _chunk("dropped-fee", "Dropped fee", " fee" * 800)
    kept = _chunk("kept-fee", "Kept fee", "The annual fee is four hundred ninety nine rupees.")
    retriever = FakeRetriever([_scored(dropped, 0.15), _scored(kept, 0.92)])
    context = _context()
    injector, llm = _injector(retriever)
    await _push_turn(injector, context, "What is the annual fee on this card?")

    assert llm.snapshots
    notes = _notes(llm.snapshots[0])
    assert len(notes) == 1
    assert "Kept fee" in notes[0]
    assert "Dropped fee" not in notes[0]
    assert notes[0].startswith(
        "Knowledge (use only if relevant; never contradict the card fact sheet):\n[1] Kept fee:"
    )
    assert len(_ENCODING.encode(notes[0])) <= 700
