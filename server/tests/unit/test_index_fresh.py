"""The committed search index must match the knowledge files it was built from."""

from __future__ import annotations

import json

import pytest

from cardagent.knowledge.catalog import repo_root
from cardagent.knowledge.chunker import load_chunks
from cardagent.knowledge.indexer import _data_hash, _record


def test_committed_index_matches_the_knowledge_files() -> None:
    manifest_path = repo_root() / "data" / "index" / "manifest.json"
    if not manifest_path.is_file():
        pytest.skip("no index built yet; run make index")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    records = [_record(chunk) for chunk in load_chunks()]
    assert manifest["n_chunks"] == len(records), "data/kb changed: run make index"
    assert manifest["data_hash"] == _data_hash(records), "data/kb changed: run make index"
