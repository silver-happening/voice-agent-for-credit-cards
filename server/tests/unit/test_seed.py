"""Seed validation does not need Postgres."""

from __future__ import annotations

import json

from cardagent.knowledge.seed import customers_path, seed_dir, session_profile, validate_seed


def test_seed_file_validates_without_a_database() -> None:
    rows = validate_seed()
    assert len(rows) == 13
    examples = validate_seed(seed_dir() / "customers.example.json")
    assert len(examples) == 2
    assert customers_path().name == "customers.json"


def test_session_profile_drops_assertion_fields() -> None:
    rows = json.loads(customers_path().read_text(encoding="utf-8"))
    for row in rows:
        profile = session_profile(row)
        dumped = profile.model_dump(mode="json")
        hidden = ("blurb", "asked_live", "expected_outcome", "expected_top_card_id", "persona_id")
        for key in hidden:
            assert key not in dumped
        assert dumped["source"] == row["source"]
        assert dumped["holds_hdfc_card"] is row["holds_hdfc_card"]
        if row.get("offer"):
            assert dumped["offer"]["card_id"] == row["offer"]["card_id"]
        else:
            assert dumped.get("offer") is None
        if row["profile"].get("email") is None:
            assert dumped.get("email") is None
