"""The call moves only along its stages. She still chooses the card."""

from __future__ import annotations

import pytest

from cardagent.contracts.call_schema import StageReached
from cardagent.conversation import (
    DECISION_TOOLS,
    ShapeError,
    allowed_targets,
    allowed_tools,
    choose_card,
    initial_state,
    next_question,
    note_disclosure,
    record_answer,
    task_message,
    transition,
)
from cardagent.conversation.state import DISCLOSURES
from cardagent.knowledge.catalog import load_catalog

CATALOG = load_catalog()
CARD = "hdfc-millennia"


def _ready_to_close():
    state = choose_card(initial_state(), CARD, CATALOG)
    state = transition(state, StageReached.recommend)
    state = transition(state, StageReached.explain)
    for kind in DISCLOSURES:
        state = note_disclosure(state, kind)
    return state


def test_a_call_starts_at_the_greeting() -> None:
    state = initial_state(
        known_fields=frozenset({"age_band"}),
        prior_summary="Asked about lounge access.",
    )
    assert state.stage is StageReached.greeting
    assert StageReached.discovery in allowed_targets(state)
    assert StageReached.close not in allowed_targets(state)
    text = task_message(state)
    assert "Last call: Asked about lounge access." in text
    assert "age_band" in text
    assert "storage" not in text.casefold()


def test_discovery_asks_the_first_blank_field_once() -> None:
    state = transition(initial_state(), StageReached.discovery)
    field_name, _prompt = next_question(state) or ("", "")
    assert field_name == "age_band"
    state = record_answer(state, "age_band")
    again, _prompt = next_question(state) or ("", "")
    assert again == "employment_type"
    assert "age_band" in task_message(state)
    with pytest.raises(ShapeError) as unknown:
        record_answer(state, "pan")
    assert unknown.value.code == "unknown_field"


def test_she_chooses_the_card_and_close_waits_for_the_three_lines() -> None:
    state = choose_card(initial_state(), CARD, CATALOG)
    state = transition(state, StageReached.explain)
    assert "Millennia" in task_message(state, card_name="Millennia")
    with pytest.raises(ShapeError) as early:
        transition(state, StageReached.close)
    assert early.value.code == "disclosures_missing"
    for kind in DISCLOSURES:
        state = note_disclosure(state, kind)
    closed = transition(state, StageReached.close)
    assert closed.stage is StageReached.close
    assert "capture_lead" in allowed_tools(closed.stage)
    done = transition(closed, StageReached.wrap_up)
    assert done.stage is StageReached.wrap_up
    assert allowed_targets(done) == frozenset()


def test_explain_without_a_card_is_refused() -> None:
    state = transition(initial_state(), StageReached.discovery)
    with pytest.raises(ShapeError) as missing:
        transition(state, StageReached.explain)
    assert missing.value.code == "card_required"
    with pytest.raises(ShapeError) as unknown:
        choose_card(state, "hdfc-yacht", CATALOG)
    assert unknown.value.code == "unknown_card"


def test_a_service_call_does_not_sell() -> None:
    state = transition(initial_state(), StageReached.service)
    assert "capture_lead" not in allowed_tools(state.stage)
    assert StageReached.recommend not in allowed_targets(state)
    assert StageReached.close not in allowed_targets(state)
    with pytest.raises(ShapeError) as pitched:
        choose_card(state, CARD, CATALOG)
    assert pitched.value.code == "sale_on_service"
    ended = transition(state, StageReached.wrap_up)
    assert ended.stage is StageReached.wrap_up


def test_two_objection_tries_then_stop() -> None:
    state = choose_card(initial_state(), CARD, CATALOG)
    state = transition(state, StageReached.recommend)
    state = transition(state, StageReached.explain)
    first = transition(state, StageReached.objection)
    assert first.objection_attempts == 1
    back = transition(first, StageReached.explain)
    second = transition(back, StageReached.objection)
    assert second.objection_attempts == 2
    back_again = transition(second, StageReached.explain)
    with pytest.raises(ShapeError) as limited:
        transition(back_again, StageReached.objection)
    assert limited.value.code == "objection_limit"
    assert "attempt 2 of 2" in task_message(second)


def test_decision_tools_are_not_offered() -> None:
    offered: set[str] = set()
    for stage in StageReached:
        offered |= allowed_tools(stage)
    assert offered.isdisjoint(DECISION_TOOLS)
    assert "capture_lead" in allowed_tools(StageReached.close)
    assert "list_cards" in allowed_tools(StageReached.recommend)
    # A caller may ask to hang up at any point, so every stage offers end_call.
    # The prompt says a question alone is never a reason to end the call.
    for stage in StageReached:
        assert "end_call" in allowed_tools(stage)


def test_a_happy_path_reaches_wrap_up() -> None:
    state = _ready_to_close()
    state = transition(state, StageReached.close)
    state = transition(state, StageReached.wrap_up)
    assert state.stage is StageReached.wrap_up
    with pytest.raises(ShapeError) as stuck:
        transition(state, StageReached.greeting)
    assert stuck.value.code == "transition_refused"


def test_the_greeting_cannot_be_interrupted_by_the_first_word() -> None:
    from cardagent.pipeline.bot import greeting_frame

    frame = greeting_frame("Namaste.")
    assert frame.interruptible is False
    assert frame.append_to_context is True
