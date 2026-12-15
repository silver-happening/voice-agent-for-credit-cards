"""Tag-based recommendation: fixed answers for fixed tags, and the golden file stays valid."""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from cardagent.knowledge.catalog import load_catalog, repo_root
from cardagent.knowledge.tags import load_vocabulary
from cardagent.tools.recommend import match_cards

CATALOG = load_catalog()
CASES: list[dict[str, Any]] = yaml.safe_load(
    (repo_root() / "data" / "eval" / "recommendation_golden.yaml").read_text(encoding="utf-8")
)["cases"]
REPEATS = 20


def _cards(case: dict[str, Any]) -> list[str]:
    result = match_cards(CATALOG, list(case["tags"]), income_band=case.get("income_band"), limit=5)
    assert result["ok"] is True
    return [card["card_id"] for card in result["data"]["cards"]]


def test_the_golden_file_is_well_formed() -> None:
    vocab = set(load_vocabulary())
    ids = [case["id"] for case in CASES]
    assert len(ids) == len(set(ids))
    for case in CASES:
        assert set(case["tags"]) <= vocab, case["id"]
        assert case["says"].strip(), case["id"]
        assert ("top" in case) != bool(case.get("empty")), case["id"]
        for card_id in [case.get("top"), *case.get("absent", [])]:
            if card_id is not None:
                assert card_id in CATALOG.ids(), case["id"]


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_the_golden_tags_rank_the_expected_cards(case: dict[str, Any]) -> None:
    cards = _cards(case)
    if case.get("empty"):
        assert cards == []
        return
    assert cards[0] == case["top"]
    assert not set(cards) & set(case.get("absent", []))


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_the_same_tags_never_change_the_answer(case: dict[str, Any]) -> None:
    first = _cards(case)
    for _ in range(REPEATS):
        assert _cards(case) == first
    reordered = {**case, "tags": list(reversed(case["tags"]))}
    assert _cards(reordered) == first
