"""list_cards returns catalog data and does not choose a card."""

from __future__ import annotations

from cardagent.knowledge.catalog import load_catalog
from cardagent.tools.cards import get_card_details, list_cards

_DECISION_KEYS = frozenset(
    {"pitched", "outcome", "recommended", "fit_reasons", "eligible", "eligibility_status"}
)


def test_list_returns_every_card_in_catalog_order() -> None:
    catalog = load_catalog()
    result = list_cards(catalog)
    assert result["ok"] is True
    cards = result["data"]["cards"]
    assert [card["id"] for card in cards] == [card.id for card in catalog.all()]
    assert len(cards) == 10


def test_query_filters_and_does_not_rank() -> None:
    catalog = load_catalog()
    result = list_cards(catalog, query="millennia yacht")
    assert result["ok"] is True
    assert result["data"]["cards"] == []

    one = list_cards(catalog, query="Millennia")
    assert [card["id"] for card in one["data"]["cards"]] == ["hdfc-millennia"]
    millennia = one["data"]["cards"][0]
    assert millennia["annual_fee_inr"] == 1000
    assert millennia["interest_rate_monthly_pct"] == 3.75
    assert _DECISION_KEYS.isdisjoint(millennia)
    assert "status" not in millennia["published_eligibility"]


def test_limit_keeps_catalog_order() -> None:
    catalog = load_catalog()
    result = list_cards(catalog, limit=2)
    ids = [card.id for card in catalog.all()]
    assert [card["id"] for card in result["data"]["cards"]] == ids[:2]


def test_bad_limit_is_refused() -> None:
    catalog = load_catalog()
    result = list_cards(catalog, limit=0)
    assert result["ok"] is False
    assert result["error"]["code"] == "invalid_limit"


def test_get_card_details_returns_one_field() -> None:
    catalog = load_catalog()
    result = get_card_details(catalog, "hdfc-regalia-gold", ["forex_markup_pct", "annual_fee_inr"])
    assert result == {
        "ok": True,
        "data": {"card": {"forex_markup_pct": 2.0, "annual_fee_inr": 2500.0}},
    }


def test_unknown_card_and_field_are_refused() -> None:
    catalog = load_catalog()
    missing = get_card_details(catalog, "hdfc-nope")
    assert missing["ok"] is False
    assert missing["error"]["code"] == "unknown_card"
    bad_field = get_card_details(catalog, "hdfc-millennia", ["pitched"])
    assert bad_field["error"]["code"] == "unknown_field"
