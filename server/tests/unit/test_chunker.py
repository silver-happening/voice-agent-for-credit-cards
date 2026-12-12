"""Load FAQ, policy, and objection files as KBChunk models."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import tiktoken

from cardagent.contracts.kb_chunk_schema import KBChunk, Type
from cardagent.knowledge.catalog import repo_root
from cardagent.knowledge.chunker import load_chunks
from cardagent.knowledge.seed import load_objections

# cl100k_base on the FAQ and policy answer body. The 80-250 token band is a
# target. Answers stay whole, so a count outside the band is not a failure.
# Outside today: 66 FAQ chunks are under 80 tokens, from faq-regalia-forex
# (17) through faq-pay-full (79). faq-late-payment (111) is inside the band.
# All seven policy chunks are inside it: policy-recording 132,
# policy-second-card 133, policy-privacy 144, policy-credit-assessment 167,
# policy-kyc 192, policy-grievance 195, policy-mitc-kfs 213.


def test_load_chunks_are_valid_and_cover_every_type() -> None:
    chunks = load_chunks()
    ids: list[str] = []
    kinds: set[Type] = set()
    for chunk in chunks:
        validated = KBChunk.model_validate(chunk.model_dump())
        assert validated == chunk
        assert chunk.text.strip()
        ids.append(chunk.id)
        kinds.add(chunk.type)
    assert len(ids) == len(set(ids))
    assert {Type.faq, Type.policy, Type.objection} <= kinds


def test_golden_expected_chunk_ids_exist() -> None:
    loaded = {chunk.id for chunk in load_chunks()}
    golden = repo_root() / "data" / "eval" / "retrieval_golden.jsonl"
    expected: set[str] = set()
    for line in golden.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        expected.update(str(chunk_id) for chunk_id in row["expected_chunk_ids"])
    missing = expected - loaded
    assert missing == set()
    assert {"faq-moneyback-annual", "policy-privacy"} <= loaded


def test_objection_text_contains_a_trigger() -> None:
    chunks = [chunk for chunk in load_chunks() if chunk.type == Type.objection]
    assert chunks
    by_id = {chunk.id: chunk for chunk in chunks}
    found = False
    for row in load_objections():
        chunk = by_id[str(row["id"])]
        triggers = row["triggers"]
        assert isinstance(triggers, list)
        if any(isinstance(trigger, str) and trigger.strip() in chunk.text for trigger in triggers):
            found = True
    assert found
    fee = by_id["fee-too-high"].model_dump(mode="json")
    assert fee["source_path"] == "data/kb/objections.yaml"
    assert fee["topic"] == "objection"
    assert fee["title"] == "Fee too high"
    assert fee["card_ids"] == ["hdfc-moneyback-plus"]
    assert "annual fee bahut zyada hai" in fee["text"]
    assert "The fee is a real cost, and it is fair to pause on it." in fee["text"]


def test_faq_and_policy_token_counts_are_measured() -> None:
    encoder = tiktoken.get_encoding("cl100k_base")
    chunks = [chunk for chunk in load_chunks() if chunk.type in {Type.faq, Type.policy}]
    assert chunks
    for chunk in chunks:
        assert chunk.text.strip()
        assert len(encoder.encode(chunk.text)) > 0


def test_duplicate_chunk_ids_are_an_error(tmp_path: Path) -> None:
    (tmp_path / "faq").mkdir()
    (tmp_path / "policies").mkdir()
    (tmp_path / "objections.yaml").write_text(
        """
- id: fee-too-high
  triggers: ["fee is too high"]
  acknowledge: The fee is a real cost.
  reframe: Say the catalog figure.
  facts_to_cite: ["hdfc-moneyback-plus.annual_fee"]
  next_step: Offer a callback.
- id: fee-too-high
  triggers: ["fee is too high"]
  acknowledge: The fee is a real cost.
  reframe: Say the catalog figure.
  facts_to_cite: ["hdfc-millennia.annual_fee"]
  next_step: Offer a callback.
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Duplicate knowledge chunk id: fee-too-high"):
        load_chunks(tmp_path)
