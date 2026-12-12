"""Indexer artifacts, without downloading the embedding model."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pytest

from cardagent.contracts.kb_chunk_schema import KBChunk
from cardagent.knowledge.indexer import EMBED_DIM, PASSAGE_PREFIX, build_index


def _chunk(chunk_id: str, text: str, *, card_ids: list[str] | None = None) -> KBChunk:
    return KBChunk.model_validate(
        {
            "id": chunk_id,
            "text": text,
            "type": "faq",
            "topic": "fees",
            "card_ids": card_ids or [],
            "source_path": "data/kb/faq/fees-and-charges.md",
            "title": chunk_id,
        }
    )


def _fake_embed(texts: Sequence[str]) -> np.ndarray:
    rows: list[np.ndarray] = []
    for index, _text in enumerate(texts):
        row = np.zeros(EMBED_DIM, dtype=np.float32)
        row[index % EMBED_DIM] = 3.0
        row[(index + 7) % EMBED_DIM] = 4.0
        rows.append(row)
    if not rows:
        return np.zeros((0, EMBED_DIM), dtype=np.float32)
    return np.stack(rows)


def _canonical_hash(records: list[dict[str, object]]) -> str:
    ordered = sorted(records, key=lambda row: str(row["id"]))
    payload = json.dumps(ordered, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _read_jsonl(path: Path) -> list[dict[str, object]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line]


def test_fake_embedder_writes_a_normalised_index(tmp_path: Path) -> None:
    seen: list[str] = []

    def embedder(texts: Sequence[str]) -> np.ndarray:
        seen.extend(texts)
        return _fake_embed(texts)

    first = _chunk("b-chunk", "Annual fee is waived after spend.", card_ids=["hdfc-millennia"])
    second = _chunk("a-chunk", "Customer asked about saalana fees today.")
    index_dir = tmp_path / "index"
    manifest = build_index([first, second], index_dir, embedder=embedder)
    again = build_index([second, first], index_dir, embedder=embedder)

    assert set(manifest) == {"model", "n_chunks", "built_at", "data_hash"}
    assert manifest["model"] == "intfloat/multilingual-e5-small"
    assert manifest["n_chunks"] == 2
    assert manifest["built_at"].endswith("Z")
    assert manifest["data_hash"] == again["data_hash"]
    assert len(manifest["data_hash"]) == 64

    matrix = np.load(index_dir / "embeddings.npy")
    assert matrix.shape == (2, EMBED_DIM)
    assert matrix.dtype == np.float32
    norms = np.linalg.norm(matrix, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-5)

    records = _read_jsonl(index_dir / "chunks.jsonl")
    assert [row["id"] for row in records] == ["a-chunk", "b-chunk"]
    assert records[0]["card_ids"] == []
    assert records[1]["card_ids"] == ["hdfc-millennia"]
    assert manifest["data_hash"] == _canonical_hash(records)
    assert (index_dir / "bm25" / "vocab.index.json").is_file()
    assert (index_dir / "bm25" / "params.index.json").is_file()

    assert seen[0].startswith(PASSAGE_PREFIX)
    assert seen[0] == f"{PASSAGE_PREFIX}{first.text}"


def test_bm25_appends_glossary_maps_to_and_skips_partial_words(tmp_path: Path) -> None:
    fees = build_index(
        [_chunk("fees", "The saalana fees apply from year two.")],
        tmp_path / "fees",
        embedder=_fake_embed,
    )
    billing = build_index(
        [_chunk("billing", "The billing cycle closes each month.")],
        tmp_path / "billing",
        embedder=_fake_embed,
    )

    fees_vocab = set(json.loads((tmp_path / "fees" / "bm25" / "vocab.index.json").read_text()))
    billing_vocab = set(
        json.loads((tmp_path / "billing" / "bm25" / "vocab.index.json").read_text())
    )
    assert {"annual", "fee"} <= fees_vocab
    assert "statement" not in billing_vocab
    assert fees["data_hash"] != billing["data_hash"]


def test_load_chunks_round_trip_with_fake_embedder(tmp_path: Path) -> None:
    from cardagent.knowledge.chunker import load_chunks

    chunks = load_chunks()
    manifest = build_index(chunks, tmp_path / "full", embedder=_fake_embed)
    matrix = np.load(tmp_path / "full" / "embeddings.npy")
    records = _read_jsonl(tmp_path / "full" / "chunks.jsonl")

    assert manifest["n_chunks"] == len(chunks) == matrix.shape[0]
    assert matrix.shape[1] == EMBED_DIM
    assert [row["id"] for row in records] == [chunk.id for chunk in chunks]
    assert manifest["data_hash"] == _canonical_hash(records)


def test_real_model_smoke_skips_when_unavailable(tmp_path: Path) -> None:
    chunk = _chunk("smoke", "Annual fee waiver after the first year.")
    try:
        manifest = build_index([chunk], tmp_path / "smoke")
    except Exception as exc:
        pytest.skip(f"multilingual-e5-small is unavailable: {exc}")

    matrix = np.load(tmp_path / "smoke" / "embeddings.npy")
    assert manifest["n_chunks"] == 1
    assert matrix.shape == (1, EMBED_DIM)
    assert matrix.dtype == np.float32
    assert np.allclose(np.linalg.norm(matrix, axis=1), 1.0, atol=1e-4)
