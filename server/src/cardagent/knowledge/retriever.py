"""Hybrid dense and BM25 retrieval over a local knowledge index.

No cross-encoder, no vector database, and no LLM call. Dense scores are a dot
product against the L2-normalised matrix from ``indexer.py``. The keyword leg
transliterates Devanagari to ITRANS, expands ``glossary_hinglish.yaml``, and
queries the ``bm25s`` index with the same letter tokenizer the indexer used.
"""

from __future__ import annotations

import asyncio
import json
import math
import os
import re
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np
from indic_transliteration import sanscript  # type: ignore[import-untyped]
from indic_transliteration.sanscript import transliterate  # type: ignore[import-untyped]

from cardagent.contracts.kb_chunk_schema import KBChunk
from cardagent.contracts.retrieval_result_schema import RetrievalResult, ScoredChunk
from cardagent.knowledge.catalog import repo_root
from cardagent.knowledge.indexer import DEFAULT_MODEL, _glossary, _text_embedding, _tokenize

RRF_K = 60
CARD_BOOST = 0.01
# Title overlap is not a ranked list in the index. IDF is added directly so a
# specific question title beats a chunk that only shares a common word.
TITLE_WEIGHT = 0.003
_TITLE_SKIP = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "can",
        "do",
        "does",
        "for",
        "from",
        "if",
        "in",
        "is",
        "it",
        "no",
        "not",
        "of",
        "on",
        "or",
        "should",
        "someone",
        "that",
        "the",
        "there",
        "this",
        "to",
        "was",
        "what",
        "with",
    }
)
DEFAULT_TOP_K = 3
DEFAULT_MIN_SCORE = 0.015
QUERY_PREFIX = "query: "
_WARMUP_QUERIES = (
    "warmup query alpha",
    "warmup query beta",
    "warmup query gamma",
)
_DEVANAGARI = re.compile(r"[\u0900-\u097F]")
_WHITESPACE = re.compile(r"\s+")

QueryEmbedder = Callable[[str], np.ndarray]


@dataclass(frozen=True, slots=True)
class _HitTable:
    """RRF before card boost, type filter, and the minimum score."""

    rrf: np.ndarray
    dense_rank: np.ndarray
    lexical_rank: np.ndarray


@dataclass(frozen=True, slots=True)
class _GlossaryEntry:
    pattern: re.Pattern[str]
    gapped: re.Pattern[str] | None
    maps_to: str


# Loanwords and function words the glossary does not list as their own terms.
# They are query-side only, so the on-disk index stays the indexer's.
_QUERY_ALIASES: tuple[tuple[str, str], ...] = (
    ("जॉइनिंग", "joining"),
    ("फीस", "fee"),
    ("सालाना", "annual"),
    ("लेट", "late"),
    ("पेमेंट", "payment"),
    ("कैश", "cash"),
    ("एडवांस", "advance"),
    ("रिप्लेसमेंट", "replacement"),
    ("ओवर", "over"),
    ("लिमिट", "limit"),
    ("उम्र", "age"),
    ("अप्लाई", "apply"),
    ("एफडी", "deposit"),
    ("एलिजिबल", "eligible"),
    ("अप्रूव्ड", "approved"),
    ("फॉरेक्स", "forex"),
    ("स्कोर", "score"),
    ("बाकी", "other"),
    ("खर्च", "spend"),
    ("न्यूनतम", "minimum"),
    ("पब्लिश", "published"),
    ("चार्ज", "charge"),
    ("सेट", "set"),
    ("मनीबैक", "moneyback"),
    ("मिलेनिया", "millennia"),
    ("रेगालिया", "regalia"),
    ("स्विगी", "swiggy"),
    ("ऑर्न्ज", "ornge"),
    ("इन्फिनिया", "infinia"),
    ("डाइनर्स", "diners"),
    ("इंडियनऑयल", "indianoil"),
    ("फ्रीडम", "freedom"),
    ("पिक्सल", "pixel"),
    ("बिल", "bill"),
    ("पूरा", "full"),
    ("कहाँ", "where"),
    ("कहां", "where"),
    ("कौन", "who"),
    ("कैसे", "how"),
    ("baaki", "other"),
    ("band karun", "close"),
    ("band karo", "close"),
    ("kaun", "who"),
    ("kahan", "where"),
    ("kaise", "how"),
    ("doosra", "second"),
)
_NO_FOLD = frozenset({"this", "plus", "his", "has", "was"})


class Retriever:
    """In-process hybrid retriever.

    ``processor`` is filled later by the retrieval injector.
    """

    processor: Any = None

    def __init__(
        self,
        *,
        chunks: list[KBChunk],
        embeddings: np.ndarray,
        bm25: Any,
        embedder: QueryEmbedder,
        model_name: str,
        glossary: tuple[_GlossaryEntry, ...],
    ) -> None:
        self._chunks = chunks
        self._embeddings = embeddings
        self._bm25 = bm25
        self._embedder = embedder
        self._model_name = model_name
        vocab = getattr(bm25, "vocab_dict", {})
        self._vocab: set[str] = set(vocab) if isinstance(vocab, dict) else set()
        self._glossary = glossary
        self._title_tokens, self._title_idf = _title_index(chunks)
        self._cpu_lock = threading.Lock()
        self._cache: dict[str, _HitTable] = {}
        self._inflight: dict[str, asyncio.Task[None]] = {}

    @classmethod
    def load(
        cls,
        index_dir: Path,
        model: str = DEFAULT_MODEL,
        *,
        embedder: QueryEmbedder | None = None,
    ) -> Retriever:
        """Load ``index_dir`` and warm dense plus BM25 with three dummy queries.

        ``embedder`` replaces the ONNX model. Tests use it with a fake index.
        ``EMBEDDING_MODEL`` overrides the default model name when set.
        """
        resolved_model = _resolve_model(model)
        manifest = _read_manifest(index_dir / "manifest.json")
        chunks = _read_chunks(index_dir / "chunks.jsonl")
        embeddings = _read_embeddings(index_dir / "embeddings.npy")
        if embeddings.shape[0] != len(chunks) or manifest["n_chunks"] != len(chunks):
            raise ValueError(
                f"index size mismatch: manifest {manifest['n_chunks']}, "
                f"chunks {len(chunks)}, embeddings {embeddings.shape[0]}"
            )
        if str(manifest["model"]).casefold() != resolved_model.casefold() and embedder is None:
            raise ValueError(f"index model {manifest['model']!r} does not match {resolved_model!r}")
        bm25 = _load_bm25(index_dir / "bm25")
        query_embedder = embedder if embedder is not None else _FastEmbedQueries(resolved_model)
        glossary = _compile_glossary(_glossary(_glossary_path()))
        retriever = cls(
            chunks=chunks,
            embeddings=embeddings,
            bm25=bm25,
            embedder=query_embedder,
            model_name=resolved_model,
            glossary=glossary,
        )
        for query in _WARMUP_QUERIES:
            retriever._search_sync(query)
        return retriever

    async def retrieve(
        self,
        query: str,
        *,
        card_ids: list[str] | None = None,
        types: list[str] | None = None,
        k: int = DEFAULT_TOP_K,
    ) -> RetrievalResult:
        """Return the top fused chunks for ``query``.

        A speculative result is reused when token Jaccard with the cached
        interim text is at least 0.8. Card boosts, type filters, and ``k``
        still apply to that cached fusion.
        """
        started = time.perf_counter()
        limit = _resolve_k(k)
        minimum = _min_score()
        key = self._best_cached_key(query)
        table: _HitTable | None = None
        speculative_hit = False
        if key is not None:
            task = self._inflight.get(key)
            if task is not None:
                await task
            table = self._cache.get(key)
            speculative_hit = table is not None
        if table is None:
            table = await asyncio.to_thread(self._search_sync, query)
            speculative_hit = False
        chosen = self._select(table, card_ids=card_ids, types=types, k=limit, minimum=minimum)
        latency_ms = (time.perf_counter() - started) * 1000.0
        return RetrievalResult(
            chunks=chosen,
            latency_ms=latency_ms,
            speculative_hit=speculative_hit,
        )

    def speculate(self, interim_text: str) -> None:
        """Start retrieval when ``interim_text`` has at least four words.

        The result is cached by normalised text (lowercase, collapsed
        whitespace) for a later ``retrieve`` call.
        """
        if len(interim_text.split()) < 4:
            return
        key = _normalise(interim_text)
        if not key or key in self._cache or key in self._inflight:
            return
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            self._cache[key] = self._search_sync(interim_text)
            return
        task = loop.create_task(self._store_speculative(interim_text, key))
        self._inflight[key] = task

    async def _store_speculative(self, text: str, key: str) -> None:
        try:
            self._cache[key] = await asyncio.to_thread(self._search_sync, text)
        finally:
            self._inflight.pop(key, None)

    def _best_cached_key(self, query: str) -> str | None:
        query_tokens = set(_normalise(query).split())
        if not query_tokens:
            return None
        best_key: str | None = None
        best_sim = 0.0
        keys = list(self._cache)
        for key in self._inflight:
            if key not in self._cache:
                keys.append(key)
        for key in keys:
            similarity = _jaccard(query_tokens, set(key.split()))
            if similarity >= 0.8 and similarity > best_sim:
                best_key = key
                best_sim = similarity
        return best_key

    def _search_sync(self, query: str) -> _HitTable:
        with self._cpu_lock:
            dense_scores = self._dense_scores(query)
            lexical_text = self._lexical_text(query)
            lexical = self._lexical_ranks(lexical_text)
            title_bonus = self._title_bonus(lexical_text)
        n = len(self._chunks)
        rrf = np.zeros(n, dtype=np.float64)
        dense_rank = np.zeros(n, dtype=np.int32)
        lexical_rank = np.zeros(n, dtype=np.int32)
        order = np.argsort(-dense_scores, kind="stable")
        for rank, index in enumerate(order.tolist(), start=1):
            dense_rank[index] = rank
            rrf[index] += 1.0 / (RRF_K + rank)
        for index, rank in lexical.items():
            lexical_rank[index] = rank
            rrf[index] += 1.0 / (RRF_K + rank)
        rrf += title_bonus
        return _HitTable(rrf=rrf, dense_rank=dense_rank, lexical_rank=lexical_rank)

    def _dense_scores(self, query: str) -> np.ndarray:
        if len(self._chunks) == 0:
            return np.zeros(0, dtype=np.float64)
        vector = _l2_normalize(self._embedder(self._query_text(query)))
        width = int(self._embeddings.shape[1])
        if vector.shape != (width,):
            raise ValueError(f"query embedding width {vector.shape[0]} != {width}")
        return cast(np.ndarray, self._embeddings @ vector)

    def _query_text(self, query: str) -> str:
        """Prefix E5 queries once. Installed fastembed does not add ``query: ``."""
        if "e5" not in self._model_name.casefold():
            return query
        if query.startswith(QUERY_PREFIX):
            return query
        return f"{QUERY_PREFIX}{query}"

    def _lexical_ranks(self, lexical_text: str) -> dict[int, int]:
        tokens = [token for token in _tokenize(lexical_text) if token in self._vocab]
        n_docs = len(self._chunks)
        if not tokens or n_docs == 0:
            return {}
        result = self._bm25.retrieve(
            [tokens],
            k=n_docs,
            sorted=True,
            show_progress=False,
            leave_progress=False,
            n_threads=0,
        )
        documents = np.asarray(result.documents[0])
        scores = np.asarray(result.scores[0], dtype=np.float64)
        ranks: dict[int, int] = {}
        rank = 1
        for index, score in zip(documents.tolist(), scores.tolist(), strict=True):
            if float(score) <= 0.0:
                break
            ranks[int(index)] = rank
            rank += 1
        return ranks

    def _title_bonus(self, lexical_text: str) -> np.ndarray:
        """Boost chunks whose question title shares specific query terms.

        Titles are not stored in the BM25 artifact. Common function words are
        ignored so a shared ``fee`` does not tie with ``late payment fee``.
        """
        bonus = np.zeros(len(self._chunks), dtype=np.float64)
        if not self._title_tokens:
            return bonus
        tokens = {
            folded
            for token in _tokenize(lexical_text)
            if (folded := _canonical(token)) not in _TITLE_SKIP
        }
        for index, title_tokens in enumerate(self._title_tokens):
            overlap = tokens & title_tokens
            if overlap:
                bonus[index] = TITLE_WEIGHT * sum(
                    self._title_idf.get(token, 0.0) for token in overlap
                )
        return bonus

    def _lexical_text(self, query: str) -> str:
        extras = self._expansions(query)
        lexical = query
        if _DEVANAGARI.search(query):
            converted = transliterate(query, sanscript.DEVANAGARI, sanscript.ITRANS)
            lexical = converted if isinstance(converted, str) else str(converted)
            extras = _merge_phrases(extras, self._expansions(lexical))
        if not extras:
            return lexical
        return f"{lexical}\n{' '.join(extras)}"

    def _expansions(self, text: str) -> list[str]:
        folded = text.casefold()
        found: list[str] = []
        seen: set[str] = set()
        for entry in self._glossary:
            if entry.pattern.search(folded) is None and (
                entry.gapped is None or entry.gapped.search(folded) is None
            ):
                continue
            key = entry.maps_to.casefold()
            if key in seen:
                continue
            seen.add(key)
            found.append(entry.maps_to)
        return found

    def _select(
        self,
        table: _HitTable,
        *,
        card_ids: list[str] | None,
        types: list[str] | None,
        k: int,
        minimum: float,
    ) -> list[ScoredChunk]:
        if k < 1 or len(self._chunks) == 0:
            return []
        scores = np.array(table.rrf, dtype=np.float64, copy=True)
        wanted = set(card_ids or [])
        if wanted:
            for index, chunk in enumerate(self._chunks):
                overlap = sum(1 for card_id in chunk.card_ids if card_id.root in wanted)
                if overlap:
                    scores[index] += CARD_BOOST * overlap
        allowed = set(types) if types is not None else None
        order = np.argsort(-scores, kind="stable")
        chosen: list[ScoredChunk] = []
        for index in order.tolist():
            score = float(scores[index])
            if score < minimum:
                break
            chunk = self._chunks[index]
            if allowed is not None and chunk.type.value not in allowed:
                continue
            dense = int(table.dense_rank[index])
            lexical = int(table.lexical_rank[index])
            chosen.append(
                ScoredChunk(
                    chunk=chunk,
                    score=score,
                    dense_rank=dense or None,
                    lexical_rank=lexical or None,
                )
            )
            if len(chosen) >= k:
                break
        return chosen


class _FastEmbedQueries:
    """Query embedder sharing the indexer's registered E5 session."""

    def __init__(self, model_name: str) -> None:
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
        self._model: Any = _text_embedding(model_name)

    def __call__(self, text: str) -> np.ndarray:
        rows = [np.asarray(row, dtype=np.float32) for row in self._model.embed([text])]
        if len(rows) != 1:
            raise ValueError(f"expected one query embedding, got {len(rows)}")
        return rows[0]


def _resolve_model(model: str) -> str:
    if model != DEFAULT_MODEL:
        return model
    override = os.environ.get("EMBEDDING_MODEL")
    if override and override.strip():
        return override.strip()
    return model


def _resolve_k(k: int) -> int:
    if k != DEFAULT_TOP_K:
        return k
    raw = os.environ.get("RAG_TOP_K")
    if raw is None or not raw.strip():
        return DEFAULT_TOP_K
    return int(raw)


def _min_score() -> float:
    raw = os.environ.get("RAG_MIN_SCORE")
    if raw is None or not raw.strip():
        return DEFAULT_MIN_SCORE
    return float(raw)


def _glossary_path() -> Path:
    return repo_root() / "data" / "kb" / "glossary_hinglish.yaml"


def _compile_glossary(entries: list[tuple[str, str]]) -> tuple[_GlossaryEntry, ...]:
    merged = list(entries)
    merged.extend(_QUERY_ALIASES)
    compiled: list[_GlossaryEntry] = []
    for term, maps_to in merged:
        folded = term.casefold()
        pattern = re.compile(rf"(?<!\w){re.escape(folded)}(?!\w)")
        compiled.append(
            _GlossaryEntry(pattern=pattern, gapped=_gapped_pattern(folded), maps_to=maps_to)
        )
    return tuple(compiled)


def _gapped_pattern(term: str) -> re.Pattern[str] | None:
    parts = term.split()
    if len(parts) < 2:
        return None
    gap = r"(?:[^\w]+(?:[^\W\d_]+[^\w]+){0,3})"
    body = gap.join(re.escape(part) for part in parts)
    return re.compile(rf"(?<!\w){body}(?!\w)")


def _canonical(token: str) -> str:
    if len(token) >= 8 and token.endswith("ment"):
        token = token[:-4]
    if len(token) > 4 and token.endswith("ed") and token[:-1].endswith("e"):
        return token[:-1]
    if (
        len(token) >= 4
        and token.endswith("s")
        and not token.endswith("ss")
        and token not in _NO_FOLD
    ):
        return token[:-1]
    return token


def _title_index(chunks: list[KBChunk]) -> tuple[list[set[str]], dict[str, float]]:
    titles: list[set[str]] = []
    document_frequency: dict[str, int] = {}
    for chunk in chunks:
        tokens = {
            folded
            for token in _tokenize(chunk.title)
            if (folded := _canonical(token)) not in _TITLE_SKIP
        }
        titles.append(tokens)
        for token in tokens:
            document_frequency[token] = document_frequency.get(token, 0) + 1
    count = len(chunks)
    idf = {
        token: math.log((count + 1) / (freq + 1)) + 1.0
        for token, freq in document_frequency.items()
    }
    return titles, idf


def _merge_phrases(first: list[str], second: list[str]) -> list[str]:
    merged = list(first)
    seen = {phrase.casefold() for phrase in first}
    for phrase in second:
        key = phrase.casefold()
        if key in seen:
            continue
        seen.add(key)
        merged.append(phrase)
    return merged


def _normalise(text: str) -> str:
    return _WHITESPACE.sub(" ", text.casefold()).strip()


def _jaccard(left: set[str], right: set[str]) -> float:
    if not left and not right:
        return 1.0
    union = left | right
    if not union:
        return 0.0
    return len(left & right) / len(union)


def _l2_normalize(vector: np.ndarray) -> np.ndarray:
    flat = np.asarray(vector, dtype=np.float32).reshape(-1)
    norm = float(np.linalg.norm(flat))
    if norm == 0.0:
        return flat
    return flat / np.float32(norm)


def _read_manifest(path: Path) -> dict[str, Any]:
    payload: Any = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} manifest is not an object")
    for key in ("model", "n_chunks", "built_at", "data_hash"):
        if key not in payload:
            raise ValueError(f"{path} manifest is missing {key}")
    return payload


def _read_chunks(path: Path) -> list[KBChunk]:
    chunks: list[KBChunk] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            chunks.append(KBChunk.model_validate_json(line))
    return chunks


def _read_embeddings(path: Path) -> np.ndarray:
    matrix = np.ascontiguousarray(np.load(path), dtype=np.float32)
    if matrix.ndim != 2:
        raise ValueError(f"{path} embeddings must be a 2-d array")
    return matrix


def _load_bm25(path: Path) -> Any:
    import bm25s  # type: ignore[import-untyped]

    return bm25s.BM25.load(
        path,
        load_corpus=False,
        mmap=False,
        show_progress=False,
        leave_progress=False,
        verbosity=0,
    )
