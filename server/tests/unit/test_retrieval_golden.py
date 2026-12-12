"""Golden-set recall and warmed query latency for the hybrid retriever."""

from __future__ import annotations

import json
import time
from collections import defaultdict

import numpy as np
import pytest

from cardagent.knowledge.catalog import repo_root
from cardagent.knowledge.chunker import load_chunks
from cardagent.knowledge.indexer import build_index
from cardagent.knowledge.retriever import Retriever

_GOLDEN = repo_root() / "data" / "eval" / "retrieval_golden.jsonl"


@pytest.fixture(scope="module")
def golden_retriever(tmp_path_factory: pytest.TempPathFactory) -> Retriever:
    index_dir = tmp_path_factory.mktemp("golden-index")
    build_index(load_chunks(), index_dir)
    return Retriever.load(index_dir)


async def test_golden_recall_and_warm_latency(golden_retriever: Retriever) -> None:
    rows = [
        json.loads(line)
        for line in _GOLDEN.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(rows) == 96

    hits: dict[str, list[float]] = defaultdict(list)
    reciprocal_ranks: list[float] = []
    misses: dict[str, list[str]] = defaultdict(list)
    latencies: list[float] = []

    for row in rows:
        expected = {str(chunk_id) for chunk_id in row["expected_chunk_ids"]}
        language = str(row["language"])
        started = time.perf_counter()
        result = await golden_retriever.retrieve(str(row["query"]))
        latencies.append((time.perf_counter() - started) * 1000.0)
        ids = [item.chunk.id for item in result.chunks]
        rank = _best_rank(ids, expected)
        reciprocal_ranks.append(0.0 if rank is None else 1.0 / rank)
        found = rank is not None and rank <= 3
        hits[language].append(1.0 if found else 0.0)
        if not found:
            misses[language].append(f"{row['id']}:{row['query']} -> {ids}")

    recall = {language: _mean(flags) for language, flags in hits.items()}
    mrr = _mean(reciprocal_ranks)
    p95 = float(np.percentile(np.asarray(latencies, dtype=np.float64), 95))
    summary = (
        f"recall={{{', '.join(f'{name}={value:.3f}' for name, value in sorted(recall.items()))}}} "
        f"mrr={mrr:.3f} p95_ms={p95:.2f}"
    )

    assert recall["en"] >= 0.9, f"{summary} misses={misses['en']}"
    assert recall["hinglish_roman"] >= 0.85, f"{summary} misses={misses['hinglish_roman']}"
    assert recall["hinglish_devanagari"] >= 0.85, (
        f"{summary} misses={misses['hinglish_devanagari']}"
    )
    assert mrr >= 0.75, summary
    assert p95 <= 25.0, summary


def _best_rank(ids: list[str], expected: set[str]) -> int | None:
    ranks = [index + 1 for index, chunk_id in enumerate(ids) if chunk_id in expected]
    if not ranks:
        return None
    return min(ranks)


def _mean(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)
