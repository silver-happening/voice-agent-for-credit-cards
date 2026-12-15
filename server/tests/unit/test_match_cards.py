"""match_cards ranks by benefit-tag overlap and gives the same answer every time."""

from __future__ import annotations

import json

from cardagent.knowledge.catalog import load_catalog, repo_root
from cardagent.knowledge.tags import load_vocabulary
from cardagent.tools.recommend import match_cards

CATALOG = load_catalog()


def _ids(result: dict[str, object]) -> list[str]:
    assert result["ok"] is True
    data = result["data"]
    assert isinstance(data, dict)
    return [card["card_id"] for card in data["cards"]]


def test_same_needs_always_give_the_same_cards() -> None:
    needs = ["high_cashback", "low_annual_fee", "online_shopping"]
    first = match_cards(CATALOG, needs)
    for _ in range(25):
        assert match_cards(CATALOG, list(needs)) == first


def test_order_of_needs_does_not_change_the_ranking() -> None:
    forward = _ids(match_cards(CATALOG, ["high_cashback", "low_annual_fee", "online_shopping"]))
    backward = _ids(match_cards(CATALOG, ["online_shopping", "low_annual_fee", "high_cashback"]))
    assert forward == backward


def test_most_matches_first_then_lower_fee() -> None:
    # Pixel and Swiggy both cover all three; Swiggy and Pixel are both Rs 500, so catalog order
    # (Swiggy before Pixel) decides. Millennia covers two and costs more.
    ids = _ids(
        match_cards(CATALOG, ["high_cashback", "low_annual_fee", "online_shopping"], limit=5)
    )
    assert ids[:2] == ["hdfc-swiggy-ornge", "hdfc-pixel-play"]
    assert ids.index("hdfc-millennia") > 1


def test_lounge_and_low_interest_never_returns_invitation_only() -> None:
    ids = _ids(match_cards(CATALOG, ["airport_lounge", "low_interest"], limit=5))
    assert "hdfc-infinia" not in ids  # no published income floor, invitation only
    assert ids[0] == "hdfc-diners-club-black"


def test_income_band_filters_cards_that_need_more_income() -> None:
    needs = ["airport_lounge", "premium"]
    assert "hdfc-regalia-gold" in _ids(match_cards(CATALOG, needs, income_band="25L+"))
    assert "hdfc-regalia-gold" not in _ids(match_cards(CATALOG, needs, income_band="6-12L"))


def test_result_says_what_is_covered_and_what_is_not() -> None:
    result = match_cards(CATALOG, ["cashback", "airport_lounge"], limit=1)
    card = result["data"]["cards"][0]
    assert card["matched_tags"] == ["cashback", "airport_lounge"]
    assert card["missing_tags"] == []
    partial = match_cards(CATALOG, ["fuel", "airport_lounge"], limit=1)
    top = partial["data"]["cards"][0]
    assert top["missing_tags"] and "Does not cover" in top["fit"]


def test_duplicates_collapse_and_unknown_tags_are_refused() -> None:
    assert match_cards(CATALOG, ["fuel", "fuel"])["data"]["needs"] == ["fuel"]
    bad = match_cards(CATALOG, ["fuel", "teleportation"])
    assert bad["ok"] is False
    assert bad["error"]["code"] == "unknown_tag"
    assert "fuel" in bad["error"]["message_for_agent"]


def test_bad_arguments_are_refused() -> None:
    assert match_cards(CATALOG, [])["error"]["code"] == "invalid_needs"
    assert match_cards(CATALOG, "fuel")["error"]["code"] == "invalid_needs"
    assert match_cards(CATALOG, ["fuel"], limit=0)["error"]["code"] == "invalid_limit"
    assert (
        match_cards(CATALOG, ["fuel"], income_band="rich")["error"]["code"] == "invalid_income_band"
    )


def test_no_match_returns_an_empty_list() -> None:
    result = match_cards(CATALOG, ["fuel"], income_band="<3L")
    assert result["ok"] is True
    assert _ids(result) == []  # every published income floor is above the "<3L" band edge


def test_tool_contract_enum_is_the_vocabulary() -> None:
    tools = json.loads((repo_root() / "contracts" / "tools.json").read_text())["tools"]
    spec = next(t for t in tools if t["function"]["name"] == "recommend_cards")["function"]
    enum = spec["parameters"]["properties"]["needs"]["items"]["enum"]
    assert enum == list(load_vocabulary())
