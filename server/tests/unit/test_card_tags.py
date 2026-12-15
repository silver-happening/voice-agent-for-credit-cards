"""Benefit tags: the vocabulary is closed and every card's tags match its published figures."""

from __future__ import annotations

import json

import pytest

from cardagent.knowledge.catalog import default_catalog_path, load_catalog
from cardagent.knowledge.tags import derive_tags, load_vocabulary, unknown_segments

VOCAB = load_vocabulary()
RAW = {card["id"]: card for card in json.loads(default_catalog_path().read_text())["cards"]}


def test_every_card_has_tags_from_the_vocabulary() -> None:
    for card in load_catalog().all():
        tags = [item.root for item in card.benefit_tags]
        assert tags, card.id
        assert set(tags) <= set(VOCAB), card.id


@pytest.mark.parametrize("card_id", sorted(RAW))
def test_stored_tags_equal_derived_tags(card_id: str) -> None:
    # Fails when someone edits a fee, rate or tag by hand. Run
    # `uv run python -m cardagent.knowledge.tags` from server/ to fix it.
    assert RAW[card_id]["benefit_tags"] == derive_tags(RAW[card_id], VOCAB)


@pytest.mark.parametrize("card_id", sorted(RAW))
def test_every_target_segment_has_a_spend_tag(card_id: str) -> None:
    assert unknown_segments(RAW[card_id], VOCAB) == set()


def test_known_facts() -> None:
    tags = {card_id: set(card["benefit_tags"]) for card_id, card in RAW.items()}
    assert "airport_lounge" in tags["hdfc-infinia"]  # unlimited, no visit count published
    assert "airport_lounge" in tags["hdfc-diners-club-black"]
    assert "airport_lounge" not in tags["hdfc-freedom"]  # not published
    assert "low_interest" in tags["hdfc-infinia"]
    assert "low_interest" not in tags["hdfc-regalia-gold"]
    assert "high_cashback" in tags["hdfc-swiggy-ornge"]
    assert "high_cashback" not in tags["hdfc-moneyback-plus"]


def test_every_derived_tag_has_a_rule() -> None:
    # A new derived tag in tags.yaml with no rule in tags.py raises KeyError here.
    for card in RAW.values():
        derive_tags(card, VOCAB)
