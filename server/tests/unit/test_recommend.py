"""Recommendation follows the record, not the persona name."""

from __future__ import annotations

import json
from typing import Any

from cardagent.knowledge.catalog import load_catalog, repo_root
from cardagent.tools.recommend import recommend

_STRIP = ("blurb", "asked_live", "expected_outcome", "expected_top_card_id")


def _fixtures() -> list[dict[str, Any]]:
    path = repo_root() / "data" / "seed" / "customers.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(rows, list)
    return rows


def _strip(row: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in row.items() if key not in _STRIP}


def test_each_fixture_matches_its_expectations_without_those_fields() -> None:
    catalog = load_catalog()
    rows = _fixtures()
    assert len(rows) == 13
    fd_people = 0
    for row in rows:
        result = recommend(_strip(row), catalog)
        assert result.card_id == row["expected_top_card_id"]
        assert result.outcome == row["expected_outcome"]
        if row["expected_top_card_id"] == "hdfc-fd":
            fd_people += 1
            assert row["offer"]["kind"] == "fd_path"
        if row.get("open_case"):
            assert result.pitched is False
            assert result.refusal == "service_call"
            assert result.outcome == "info_only"
    assert fd_people == 3


def test_names_and_expected_fields_do_not_change_the_result() -> None:
    catalog = load_catalog()
    source = (repo_root() / "server" / "src" / "cardagent" / "tools" / "recommend.py").read_text(
        encoding="utf-8"
    )
    for name in ("Ananya", "Kabir", "Ritu", "Vikram", "Neha", "Aarav", "Imran"):
        assert name not in source
    for row in _fixtures():
        stripped = _strip(row)
        stripped["persona_id"] = "renamed"
        stripped["display_name"] = "Renamed Person"
        stripped["expected_top_card_id"] = "hdfc-fd"
        stripped["expected_outcome"] = "lead"
        result = recommend(stripped, catalog)
        assert result.card_id == row["expected_top_card_id"]
        assert result.outcome == row["expected_outcome"]


def test_fd_path_comes_from_the_record_when_the_offer_is_removed() -> None:
    catalog = load_catalog()
    fd_rows = [row for row in _fixtures() if row["expected_top_card_id"] == "hdfc-fd"]
    assert len(fd_rows) == 3
    for row in fd_rows:
        stripped = _strip(row)
        stripped["offer"] = None
        stripped["persona_id"] = "not-a-name"
        stripped["display_name"] = "Not a name"
        result = recommend(stripped, catalog)
        assert result.card_id == "hdfc-fd"
        assert result.kind == "fd_path"
        assert result.outcome == "callback"


def test_empty_record_scores_to_the_fd_path_and_a_filled_record_scores_spend() -> None:
    catalog = load_catalog()
    empty = recommend(
        {
            "source": "empty",
            "holds_hdfc_card": False,
            "offer": None,
            "open_case": None,
            "profile": {},
        },
        catalog,
    )
    assert empty.card_id == "hdfc-fd"
    assert empty.outcome == "callback"

    online = recommend(
        {
            "source": "web_lead",
            "holds_hdfc_card": False,
            "offer": None,
            "open_case": None,
            "profile": {
                "employment_type": "salaried",
                "credit_score_band": "750+",
                "income_band_annual": "12-25L",
                "monthly_spend_band": "25-50k",
                "spend_categories": ["online_shopping"],
                "existing_cards": [],
            },
        },
        catalog,
    )
    assert online.card_id == "hdfc-millennia"
    assert online.outcome == "lead"

    travel = recommend(
        {
            "source": "existing_customer",
            "holds_hdfc_card": False,
            "offer": None,
            "open_case": None,
            "profile": {
                "employment_type": "salaried",
                "credit_score_band": "750+",
                "income_band_annual": "25L+",
                "monthly_spend_band": "50-100k",
                "spend_categories": ["travel"],
                "existing_cards": ["Axis Magnus"],
            },
        },
        catalog,
    )
    assert travel.card_id == "hdfc-regalia-gold"
    assert travel.outcome == "lead"


def test_offer_wins_over_spend_and_a_second_card_is_refused() -> None:
    catalog = load_catalog()
    offer = recommend(
        {
            "source": "existing_customer",
            "holds_hdfc_card": False,
            "offer": {"card_id": "hdfc-millennia", "kind": "new_card"},
            "open_case": None,
            "profile": {
                "employment_type": "salaried",
                "credit_score_band": "750+",
                "income_band_annual": "25L+",
                "monthly_spend_band": "50-100k",
                "spend_categories": ["travel"],
                "existing_cards": [],
            },
        },
        catalog,
    )
    assert offer.card_id == "hdfc-millennia"
    assert offer.kind == "new_card"

    second = recommend(
        {
            "source": "existing_customer",
            "holds_hdfc_card": True,
            "offer": {"card_id": "hdfc-millennia", "kind": "new_card"},
            "open_case": None,
            "profile": {"existing_cards": ["HDFC Millennia"]},
        },
        catalog,
    )
    assert second.card_id is None
    assert second.pitched is False
    assert second.refusal == "second_card"
    assert second.outcome == "info_only"
