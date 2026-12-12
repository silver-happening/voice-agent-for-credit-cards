"""Retriever fusion, filters, and speculative reuse on a tiny fake index."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path

import numpy as np
import pytest

from cardagent.contracts.kb_chunk_schema import KBChunk
from cardagent.knowledge.indexer import build_index
from cardagent.knowledge.retriever import Retriever

VectorFn = Callable[[str], np.ndarray]


def _chunk(
    chunk_id: str,
    text: str,
    *,
    kind: str = "faq",
    card_ids: list[str] | None = None,
) -> KBChunk:
    return KBChunk.model_validate(
        {
            "id": chunk_id,
            "text": text,
            "type": kind,
            "topic": "topic",
            "card_ids": card_ids or [],
            "source_path": "data/kb/faq/unit.md",
            "title": chunk_id,
        }
    )


def _body(text: str) -> str:
    if text.startswith("passage: "):
        return text.removeprefix("passage: ")
    if text.startswith("query: "):
        return text.removeprefix("query: ")
    return text


def _axis(index: int, *, primary: float = 0.0) -> np.ndarray:
    vector = np.zeros(384, dtype=np.float32)
    vector[0] = np.float32(primary)
    if index > 0:
        vector[index] = np.float32(1.0)
    elif primary == 0.0:
        vector[0] = np.float32(1.0)
    return vector


def _load(directory: Path, chunks: list[KBChunk], vectors_for: VectorFn) -> Retriever:
    index_dir = directory / "index"

    def embed(texts: Sequence[str]) -> np.ndarray:
        return np.stack([vectors_for(text) for text in texts])

    build_index(chunks, index_dir, embedder=embed)
    return Retriever.load(index_dir, embedder=vectors_for)


async def test_rrf_prefers_the_lexical_hit_over_a_dense_only_neighbor(tmp_path: Path) -> None:
    chunks = [
        _chunk("lex", "lexicaltoken lexicaltoken"),
        _chunk("dense", "unrelatedtoken"),
    ]

    def vectors_for(text: str) -> np.ndarray:
        body = _body(text)
        if body == "lexicaltoken please rank":
            return _axis(0, primary=1.0)
        if "unrelatedtoken" in body:
            return _axis(0, primary=1.0)
        if "lexicaltoken" in body:
            return _axis(1)
        return _axis(2)

    retriever = _load(tmp_path, chunks, vectors_for)
    result = await retriever.retrieve("lexicaltoken please rank", k=2)
    assert [item.chunk.id for item in result.chunks] == ["lex", "dense"]
    lexical, dense = result.chunks
    assert lexical.dense_rank == 2
    assert lexical.lexical_rank == 1
    assert lexical.score == pytest.approx(1 / 62 + 1 / 61)
    assert dense.dense_rank == 1
    assert dense.lexical_rank is None
    assert dense.score == pytest.approx(1 / 61)
    assert result.speculative_hit is False


async def test_card_id_boost_reorders_an_otherwise_tied_pair(tmp_path: Path) -> None:
    chunks = [
        _chunk("other-card", "annualfeeunique", card_ids=["hdfc-regalia-gold"]),
        _chunk("match-card", "Annualfeeunique", card_ids=["hdfc-millennia"]),
    ]

    def vectors_for(text: str) -> np.ndarray:
        body = _body(text)
        if body == "Annualfeeunique":
            return _axis(1, primary=0.2)
        if "annualfeeunique" in body.casefold():
            return _axis(0, primary=1.0)
        return _axis(3)

    retriever = _load(tmp_path, chunks, vectors_for)
    plain = await retriever.retrieve("annualfeeunique", k=2)
    boosted = await retriever.retrieve("annualfeeunique", card_ids=["hdfc-millennia"], k=2)
    assert [item.chunk.id for item in plain.chunks] == ["other-card", "match-card"]
    assert [item.chunk.id for item in boosted.chunks] == ["match-card", "other-card"]
    plain_match = next(item for item in plain.chunks if item.chunk.id == "match-card")
    boosted_match = next(item for item in boosted.chunks if item.chunk.id == "match-card")
    assert boosted_match.score == pytest.approx(plain_match.score + 0.01)


async def test_type_filter_keeps_only_the_requested_chunk_type(tmp_path: Path) -> None:
    chunks = [
        _chunk("faq-chunk", "sharedtoken", kind="faq"),
        _chunk("policy-chunk", "sharedtoken", kind="policy"),
    ]

    def vectors_for(text: str) -> np.ndarray:
        if "sharedtoken" in _body(text):
            return _axis(0, primary=1.0)
        return _axis(3)

    retriever = _load(tmp_path, chunks, vectors_for)
    policy = await retriever.retrieve("sharedtoken", types=["policy"], k=3)
    faq = await retriever.retrieve("sharedtoken", types=["faq"], k=3)
    assert [item.chunk.id for item in policy.chunks] == ["policy-chunk"]
    assert [item.chunk.id for item in faq.chunks] == ["faq-chunk"]


async def test_min_score_drops_dense_ranks_past_the_rrf_cutoff(tmp_path: Path) -> None:
    chunks = [_chunk("target", "targettoken")]
    chunks.extend(_chunk(f"filler-{index}", f"filler-{index}") for index in range(11))

    def vectors_for(text: str) -> np.ndarray:
        body = _body(text)
        if body == "targettoken":
            return _axis(0, primary=1.0)
        if body.startswith("filler-"):
            index = int(body.split("-", 1)[1])
            return _axis(index + 1, primary=0.3 - index * 0.02)
        return _axis(20)

    retriever = _load(tmp_path, chunks, vectors_for)
    result = await retriever.retrieve("targettoken", k=20)
    ids = [item.chunk.id for item in result.chunks]
    assert ids[0] == "target"
    assert len(ids) == 6
    assert "filler-4" in ids
    assert "filler-5" not in ids
    assert "filler-10" not in ids
    assert min(item.score for item in result.chunks) >= 0.015


async def test_speculative_reuse_when_jaccard_is_high(tmp_path: Path) -> None:
    calls = {"n": 0}

    def vectors_for(text: str) -> np.ndarray:
        calls["n"] += 1
        if "annual" in _body(text):
            return _axis(0, primary=1.0)
        return _axis(4)

    retriever = _load(tmp_path, [_chunk("fee", "annual fee details")], vectors_for)
    after_warmup = calls["n"]
    retriever.speculate("what is the annual fee")
    reused = await retriever.retrieve("what is the annual fee please")
    assert reused.speculative_hit is True
    assert reused.chunks[0].chunk.id == "fee"
    assert calls["n"] == after_warmup + 1

    different = await retriever.retrieve("lounge access for regalia gold")
    assert different.speculative_hit is False
    assert calls["n"] == after_warmup + 2


async def test_short_interim_text_is_not_reused(tmp_path: Path) -> None:
    retriever = _load(
        tmp_path,
        [_chunk("fee", "annual fee details")],
        lambda text: _axis(0, primary=1.0),
    )
    retriever.speculate("only three words")
    result = await retriever.retrieve("only three words")
    assert result.speculative_hit is False


async def test_devanagari_transliteration_expands_the_glossary(tmp_path: Path) -> None:
    def vectors_for(text: str) -> np.ndarray:
        if "annual fee is five hundred" in _body(text):
            return _axis(0, primary=1.0)
        return _axis(5)

    retriever = _load(
        tmp_path,
        [_chunk("fee", "annual fee is five hundred")],
        vectors_for,
    )
    result = await retriever.retrieve("वार्षिक शुल्क कितना है अभी")
    assert result.speculative_hit is False
    assert result.chunks[0].chunk.id == "fee"
    assert result.chunks[0].lexical_rank == 1


async def test_env_top_k_and_min_score(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def vectors_for(text: str) -> np.ndarray:
        if "targettoken" in _body(text):
            return _axis(0, primary=1.0)
        return _axis(6)

    retriever = _load(
        tmp_path,
        [
            _chunk("one", "targettoken alpha"),
            _chunk("two", "targettoken beta"),
        ],
        vectors_for,
    )
    monkeypatch.setenv("RAG_TOP_K", "1")
    capped = await retriever.retrieve("targettoken")
    assert len(capped.chunks) == 1
    monkeypatch.setenv("RAG_MIN_SCORE", "1")
    emptied = await retriever.retrieve("targettoken", k=2)
    assert emptied.chunks == []


def test_processor_starts_unset() -> None:
    assert Retriever.processor is None
