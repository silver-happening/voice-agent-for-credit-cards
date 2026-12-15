"""The live tag-mapping check parses replies and grades them. No network here."""

from __future__ import annotations

import json
from typing import Any

from cardagent.evals import tag_mapping as tm
from cardagent.knowledge.catalog import load_catalog

CATALOG = load_catalog()
CASE = next(c for c in tm.load_cases() if c["id"] == "cashback-online-shopper")


def _reply(needs: list[str] | None, name: str = "recommend_cards") -> dict[str, Any]:
    if needs is None:
        return {"choices": [{"message": {"content": "Sure, tell me more."}}]}
    call = {"function": {"name": name, "arguments": json.dumps({"needs": needs})}}
    return {"choices": [{"message": {"tool_calls": [call]}}]}


def test_the_payload_offers_the_real_tool_in_the_discovery_stage() -> None:
    payload = tm.build_payload(CASE)
    names = {tool["function"]["name"] for tool in payload["tools"]}
    assert {"recommend_cards", "move_stage", "update_customer_profile"} <= names
    assert "Current stage" in payload["messages"][0]["content"]
    assert payload["messages"][-1] == {"role": "user", "content": CASE["says"]}


def test_reading_tags_from_a_reply() -> None:
    assert tm.read_tags(_reply(["fuel", "low_annual_fee"])) == frozenset({"fuel", "low_annual_fee"})
    assert tm.read_tags(_reply(None)) is None
    assert tm.read_tags(_reply(["fuel"], name="list_cards")) is None
    assert tm.read_tags({}) is None


def test_grading_uses_the_fixed_ranking() -> None:
    good = tm.grade(CASE, tm.read_tags(_reply(["high_cashback", "online_shopping"])), CATALOG)
    assert good.called_tool and good.top == CASE["top"]
    off = tm.grade(CASE, tm.read_tags(_reply(["premium", "travel"])), CATALOG)
    assert off.top != CASE["top"]
    silent = tm.grade(CASE, None, CATALOG)
    assert silent.called_tool is False and silent.top is None


def test_summary_counts_runs_tags_and_stability() -> None:
    tags = [["high_cashback", "online_shopping"], ["high_cashback"], None]
    outcomes = [tm.grade(CASE, tm.read_tags(_reply(t)) if t else None, CATALOG) for t in tags]
    row = tm.summarise(CASE, outcomes)
    assert row["runs"] == 3
    assert row["exact_tags"] == 1
    assert row["no_tool_call"] == 1
    assert row["right_top"] == 2
