"""Build the on-disk hybrid index for knowledge chunks.

Artifacts written under ``index_dir`` (names are fixed for the retriever):

- ``embeddings.npy``: float32 array, shape ``(N, 384)``, each row L2-normalised
- ``chunks.jsonl``: one JSON object per line, same order as the embedding rows.
  Fields: id, text, type, topic, card_ids, source_path, title
- ``bm25/``: a ``bm25s.BM25.save`` directory over the English chunk text plus
  glossary ``maps_to`` phrases whose term appears in that text
- ``manifest.json``: model, n_chunks, built_at (ISO-8601 UTC), data_hash

``data_hash`` is the sha256 hex digest of the UTF-8 bytes of a canonical JSON
list of those chunk objects sorted by id. Canonical means ``sort_keys=True``,
no extra whitespace, and non-ASCII characters left as UTF-8 (not ``\\u``
escapes). ``built_at`` is not part of the hash.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import TypedDict

import numpy as np
import yaml
from fastembed import TextEmbedding

from cardagent.contracts.kb_chunk_schema import KBChunk
from cardagent.knowledge.catalog import repo_root

DEFAULT_MODEL = "intfloat/multilingual-e5-small"
EMBED_DIM = 384
PASSAGE_PREFIX = "passage: "

# fastembed 0.9.1 does not prepend "passage: " for this model. TextEmbedding.embed
# and passage_embed forward the caller strings unchanged, and
# intfloat/multilingual-e5-small is not in the built-in registry (the ONNX file
# is registered below). E5 requires the prefix, so _passage_texts adds it once.
_E5_MODEL_FILE = "onnx/model_qint8_avx512_vnni.onnx"
_TERM_BOUNDARY = re.compile(r"[^\W\d_]+", re.UNICODE)

Embedder = Callable[[Sequence[str]], np.ndarray]
_models: dict[str, TextEmbedding] = {}


class IndexManifest(TypedDict):
    model: str
    n_chunks: int
    built_at: str
    data_hash: str


def build_index(
    chunks: list[KBChunk],
    index_dir: Path,
    *,
    model_name: str = DEFAULT_MODEL,
    embedder: Embedder | None = None,
) -> IndexManifest:
    """Write the four index artifacts and return the manifest."""
    index_dir.mkdir(parents=True, exist_ok=True)
    records = [_record(chunk) for chunk in chunks]
    matrix = _embed_records(records, model_name=model_name, embedder=embedder)
    _write_embeddings(index_dir / "embeddings.npy", matrix)
    _write_jsonl(index_dir / "chunks.jsonl", records)
    glossary = _glossary(repo_root() / "data" / "kb" / "glossary_hinglish.yaml")
    _write_bm25(index_dir / "bm25", records, glossary)
    manifest: IndexManifest = {
        "model": model_name,
        "n_chunks": len(records),
        "built_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "data_hash": _data_hash(records),
    }
    (index_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    """CLI for ``python -m cardagent.knowledge.indexer``."""
    from cardagent.knowledge.chunker import load_chunks

    raw_dir = os.environ.get("INDEX_DIR")
    index_dir = Path(raw_dir) if raw_dir else repo_root() / "data" / "index"
    model_name = os.environ.get("EMBEDDING_MODEL") or DEFAULT_MODEL
    manifest = build_index(load_chunks(), index_dir, model_name=model_name)
    print(json.dumps(manifest))


def _record(chunk: KBChunk) -> dict[str, object]:
    return {
        "id": chunk.id,
        "text": chunk.text,
        "type": chunk.type.value,
        "topic": chunk.topic,
        "card_ids": [card_id.root for card_id in chunk.card_ids],
        "source_path": chunk.source_path,
        "title": chunk.title,
    }


def _data_hash(records: Sequence[dict[str, object]]) -> str:
    ordered = sorted(records, key=lambda row: str(row["id"]))
    payload = json.dumps(ordered, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _embed_records(
    records: Sequence[dict[str, object]],
    *,
    model_name: str,
    embedder: Embedder | None,
) -> np.ndarray:
    texts = _passage_texts([str(row["text"]) for row in records], model_name)
    raw = _fastembed(texts, model_name) if embedder is None else np.asarray(embedder(texts))
    return _l2_normalize(raw, expected_rows=len(records))


def _passage_texts(texts: Sequence[str], model_name: str) -> list[str]:
    """Add the E5 passage prefix when this process has to supply it.

    See the module-level note: installed fastembed does not add it.
    """
    if "e5" not in model_name.lower():
        return list(texts)
    prefixed: list[str] = []
    for text in texts:
        if text.startswith(PASSAGE_PREFIX):
            prefixed.append(text)
        else:
            prefixed.append(f"{PASSAGE_PREFIX}{text}")
    return prefixed


def _fastembed(texts: list[str], model_name: str) -> np.ndarray:
    if not texts:
        return np.zeros((0, EMBED_DIM), dtype=np.float32)
    model = _text_embedding(model_name)
    rows = [np.asarray(row, dtype=np.float32) for row in model.embed(texts)]
    return np.stack(rows, axis=0)


def _text_embedding(model_name: str) -> TextEmbedding:
    cached = _models.get(model_name)
    if cached is not None:
        return cached
    if model_name.lower() == DEFAULT_MODEL.lower():
        _register_e5_small()
    model = TextEmbedding(model_name=model_name)
    _models[model_name] = model
    return model


def _register_e5_small() -> None:
    """Register the ~118MB int8 ONNX export when fastembed does not ship it."""
    from fastembed.common.model_description import ModelSource, PoolingType

    supported = TextEmbedding.list_supported_models()
    if any(str(item.get("model", "")).lower() == DEFAULT_MODEL.lower() for item in supported):
        return
    TextEmbedding.add_custom_model(
        model=DEFAULT_MODEL,
        pooling=PoolingType.MEAN,
        normalization=True,
        sources=ModelSource(hf=DEFAULT_MODEL),
        dim=EMBED_DIM,
        model_file=_E5_MODEL_FILE,
        description="int8 ONNX export of intfloat/multilingual-e5-small (~118MB).",
        license="mit",
        size_in_gb=0.12,
    )


def _l2_normalize(raw: np.ndarray, *, expected_rows: int) -> np.ndarray:
    if expected_rows == 0:
        return np.zeros((0, EMBED_DIM), dtype=np.float32)
    matrix = np.asarray(raw, dtype=np.float32)
    if matrix.ndim == 1:
        matrix = matrix.reshape(1, -1)
    expected = (expected_rows, EMBED_DIM)
    if matrix.shape != expected:
        raise ValueError(f"expected embeddings shape {expected}, got {matrix.shape}")
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    safe = np.where(norms > 0, norms, np.float32(1.0)).astype(np.float32)
    return (matrix / safe).astype(np.float32, copy=False)


def _write_embeddings(path: Path, matrix: np.ndarray) -> None:
    np.save(path, matrix)


def _write_jsonl(path: Path, records: Sequence[dict[str, object]]) -> None:
    lines = [json.dumps(record, ensure_ascii=False) for record in records]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def _write_bm25(
    path: Path,
    records: Sequence[dict[str, object]],
    glossary: list[tuple[str, str]],
) -> None:
    import bm25s  # type: ignore[import-untyped]

    documents = [_bm25_text(str(row["text"]), glossary) for row in records]
    # An empty token keeps a zero-chunk index saveable. bm25s rejects a corpus
    # with no documents, and a real build always has chunks.
    tokens = [_tokenize(document) or [""] for document in documents] or [[""]]
    retriever = bm25s.BM25()
    retriever.index(tokens, show_progress=False)
    retriever.save(path, show_progress=False)


def _bm25_text(text: str, glossary: list[tuple[str, str]]) -> str:
    folded = text.casefold()
    extras: list[str] = []
    seen: set[str] = set()
    for term, maps_to in glossary:
        if not _term_in_text(term, folded):
            continue
        key = maps_to.casefold()
        if key in seen:
            continue
        seen.add(key)
        extras.append(maps_to)
    if not extras:
        return text
    return f"{text}\n{' '.join(extras)}"


def _term_in_text(term: str, folded_text: str) -> bool:
    pattern = rf"(?<!\w){re.escape(term.casefold())}(?!\w)"
    return re.search(pattern, folded_text) is not None


def _tokenize(text: str) -> list[str]:
    return _TERM_BOUNDARY.findall(text.casefold())


def _glossary(path: Path) -> list[tuple[str, str]]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, list):
        raise ValueError(f"{path} glossary must be a list")
    entries: list[tuple[str, str]] = []
    for row in loaded:
        if not isinstance(row, dict):
            continue
        term = row.get("term")
        maps_to = row.get("maps_to")
        if isinstance(term, str) and isinstance(maps_to, str) and term.strip() and maps_to.strip():
            entries.append((term.strip(), maps_to.strip()))
    return entries


if __name__ == "__main__":
    main()
