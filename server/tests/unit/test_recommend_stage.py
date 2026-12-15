"""recommend_cards is offered only where a card is picked, and runs through the live call."""

from __future__ import annotations

from cardagent.contracts.call_schema import StageReached
from cardagent.conversation import DECISION_TOOLS, allowed_tools, task_message
from cardagent.conversation.flow import initial_state, transition
from cardagent.knowledge.catalog import load_catalog
from cardagent.pipeline.live import LiveCall

CATALOG = load_catalog()
PICKS = {StageReached.discovery, StageReached.recommend}


def _call() -> LiveCall:
    return LiveCall(CATALOG, use_database=False)


def test_only_the_card_picking_stages_offer_the_ranking_tool() -> None:
    for stage in StageReached:
        assert (stage in PICKS) is ("recommend_cards" in allowed_tools(stage)), stage


def test_an_eligibility_verdict_is_still_never_offered() -> None:
    assert set(DECISION_TOOLS) == {"check_eligibility"}
    for stage in StageReached:
        assert "check_eligibility" not in allowed_tools(stage)


def test_the_tool_schema_carries_the_tag_enum_in_those_stages() -> None:
    call = _call()
    assert "recommend_cards" not in {s.name for s in call.tool_schemas()}  # greeting
    call.state = transition(initial_state(), StageReached.discovery)
    schemas = {s.name: s for s in call.tool_schemas()}
    spec = schemas["recommend_cards"]
    assert spec.required == ["needs"]
    assert "high_cashback" in spec.properties["needs"]["items"]["enum"]


def test_stage_prompts_tell_her_to_use_the_ranking() -> None:
    for stage in PICKS:
        state = transition(initial_state(), stage)
        assert "recommend_cards" in task_message(state)


async def test_dispatch_ranks_in_discovery_and_refuses_elsewhere() -> None:
    call = _call()
    refused = await call.dispatch("recommend_cards", {"needs": ["fuel"]})
    assert refused["error"]["code"] == "tool_not_in_stage"  # still on the greeting
    moved = await call.dispatch("move_stage", {"stage": "discovery"})
    assert moved["ok"] is True
    first = await call.dispatch(
        "recommend_cards", {"needs": ["high_cashback", "low_annual_fee"], "limit": 2}
    )
    assert first["ok"] is True
    assert first["data"]["cards"][0]["card_id"] == "hdfc-swiggy-ornge"
    same = {"needs": ["high_cashback", "low_annual_fee"], "limit": 2}
    swapped = {"needs": ["low_annual_fee", "high_cashback"], "limit": 2}
    for _ in range(10):
        assert await call.dispatch("recommend_cards", same) == first
        reordered = await call.dispatch("recommend_cards", swapped)
        assert [c["card_id"] for c in reordered["data"]["cards"]] == [
            c["card_id"] for c in first["data"]["cards"]
        ]
    bad = await call.dispatch("recommend_cards", {"needs": ["nonsense"]})
    assert bad["error"]["code"] == "unknown_tag"


async def _in_discovery() -> LiveCall:
    call = _call()
    assert (await call.dispatch("move_stage", {"stage": "discovery"}))["ok"] is True
    return call


async def test_an_unranked_card_is_refused() -> None:
    call = await _in_discovery()
    refused = await call.dispatch(
        "move_stage", {"stage": "recommend", "card_id": "hdfc-regalia-gold"}
    )
    assert refused["error"]["code"] == "card_not_ranked"
    assert "recommend_cards" in refused["error"]["message_for_agent"]
    assert call.state.active_card_id is None
    assert call.state.stage is StageReached.discovery


async def test_a_ranked_card_may_be_chosen_including_the_runner_up() -> None:
    call = await _in_discovery()
    ranked = await call.dispatch(
        "recommend_cards", {"needs": ["high_cashback", "online_shopping"], "limit": 3}
    )
    top, runner_up = (c["card_id"] for c in ranked["data"]["cards"][:2])
    assert (await call.dispatch("move_stage", {"stage": "recommend", "card_id": runner_up}))["ok"]
    assert call.state.active_card_id == runner_up
    assert (await call.dispatch("move_stage", {"stage": "explain", "card_id": top}))["ok"]
    assert call.state.active_card_id == top


async def test_a_card_the_caller_names_may_be_chosen() -> None:
    call = await _in_discovery()
    call.note_caller_line("Mujhe Regalia ke baare mein batao")
    moved = await call.dispatch(
        "move_stage", {"stage": "recommend", "card_id": "hdfc-regalia-gold"}
    )
    assert moved["ok"] is True
    other = await call.dispatch("move_stage", {"stage": "explain", "card_id": "hdfc-infinia"})
    assert other["error"]["code"] == "card_not_ranked"


async def test_the_card_already_in_view_and_a_record_offer_stay_allowed() -> None:
    call = await _in_discovery()
    call.offer_card_id = "hdfc-millennia"
    assert (await call.dispatch("move_stage", {"stage": "recommend", "card_id": "hdfc-millennia"}))[
        "ok"
    ]
    again = await call.dispatch("move_stage", {"stage": "explain", "card_id": "hdfc-millennia"})
    assert again["ok"] is True


async def test_service_and_unknown_ids_keep_their_own_errors() -> None:
    call = await _in_discovery()
    unknown = await call.dispatch("move_stage", {"stage": "recommend", "card_id": "no-such-card"})
    assert unknown["error"]["code"] == "unknown_card"
    moved = await call.dispatch("move_stage", {"stage": "service"})
    assert moved["ok"] is True
    pitched = await call.dispatch("move_stage", {"stage": "wrap_up", "card_id": "hdfc-millennia"})
    assert pitched["error"]["code"] == "sale_on_service"


def test_card_names_are_found_in_a_callers_words() -> None:
    from cardagent.tools.recommend import named_cards

    assert named_cards("Tell me about the Millennia card", CATALOG) == {"hdfc-millennia"}
    assert named_cards("indian oil wala card", CATALOG) == {"hdfc-indianoil"}
    assert named_cards("Tata Neu ya Swiggy wala", CATALOG) == {
        "hdfc-tata-neu-infinity",
        "hdfc-swiggy-ornge",
    }
    assert named_cards("I want cashback and a low fee", CATALOG) == set()
    assert named_cards("millenniaa", CATALOG) == set()  # a name inside another word is not a name
