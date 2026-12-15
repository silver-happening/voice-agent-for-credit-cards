"""A live call loads notes and stages. It still does not choose the card."""

from __future__ import annotations

from pathlib import Path

from cardagent.contracts.call_schema import StageReached
from cardagent.conversation.flow import transition
from cardagent.conversation.state import DISCLOSURES
from cardagent.guardrails.output import SentenceGuard
from cardagent.knowledge.catalog import load_catalog
from cardagent.pipeline.bot import greeting_text, opening_context
from cardagent.pipeline.deps import StubRetriever
from cardagent.pipeline.live import LiveCall, LiveTools, greeting_extra, live_deps
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import CallStartParams

CATALOG = load_catalog()
CARD = "hdfc-millennia"


def _call() -> LiveCall:
    return LiveCall(CATALOG, use_database=False)


def _names(call: LiveCall) -> set[str]:
    return {schema.name for schema in call.tool_schemas()}


def test_greeting_adds_one_line_only_for_a_known_caller() -> None:
    assert greeting_extra() is None
    assert greeting_extra(open_case="Fee charged twice") == (
        "I can see an open request: Fee charged twice."
    )
    assert greeting_extra(offer=True, last_summary="Asked about lounge access.") == (
        "There is an offer on your record."
    )
    assert greeting_extra(last_summary="Asked about lounge access.") == (
        "Last time, Asked about lounge access."
    )


async def test_a_call_without_a_database_still_starts() -> None:
    call = _call()
    params = CallStartParams(
        call_id=uuid7(),
        visitor_id=uuid7(),
        phone_e164="+919876543210",
        persona_id=None,
        client_tz="Asia/Kolkata",
        remote_ip_hash="hash",
    )
    await call.open(params)
    assert call.call_stored is False
    assert "nothing yet" in call.prompt_suffix()
    assert "The greeting has already been spoken" in call.prompt_suffix()
    assert call.greeting_line is None
    content, greeting, schemas = opening_context(CATALOG, call, LiveTools(call))
    assert "Call so far:" in content
    assert greeting == greeting_text()
    assert schemas is not None
    assert "move_stage" in {schema.name for schema in schemas}


def test_greeting_tools_exclude_a_lead_and_the_decision_tools() -> None:
    names = _names(_call())
    assert "move_stage" in names
    assert "update_customer_profile" in names
    assert "capture_lead" not in names
    assert "recommend_cards" not in names
    assert "check_eligibility" not in names
    assert "list_cards" not in names


async def test_she_moves_to_close_only_after_the_three_lines() -> None:
    call = _call()
    call.note_caller_line("Tell me about the Millennia card")  # a card must be ranked or named
    early = await call.dispatch(
        "move_stage",
        {"stage": "explain", "card_id": CARD},
    )
    assert early["ok"] is True
    refused = await call.dispatch("move_stage", {"stage": "close"})
    assert refused["error"]["code"] == "disclosures_missing"
    closed = await call.dispatch(
        "move_stage",
        {"stage": "close", "said": list(DISCLOSURES)},
    )
    assert closed["ok"] is True
    assert call.state.stage is StageReached.close
    assert "capture_lead" in _names(call)
    cards = await call.dispatch("list_cards", {"query": "millennia", "limit": 5})
    assert cards["ok"] is True
    assert cards["data"]["cards"][0]["id"] == CARD


async def test_a_service_call_cannot_pick_a_card() -> None:
    call = _call()
    moved = await call.dispatch("move_stage", {"stage": "service"})
    assert moved["ok"] is True
    pitched = await call.dispatch("move_stage", {"stage": "wrap_up", "card_id": CARD})
    assert pitched["error"]["code"] == "sale_on_service"
    assert "capture_lead" not in _names(call)


async def test_a_profile_answer_is_not_asked_again_when_storage_is_down() -> None:
    call = _call()
    await call.dispatch("move_stage", {"stage": "discovery"})
    saved = await call.dispatch(
        "update_customer_profile",
        {"fields": {"age_band": "25-34"}},
    )
    assert saved["error"]["code"] == "memory_unavailable"
    assert "age_band" in call.state.known_fields
    assert "Already known: age_band." in call.prompt_suffix()
    assert "salaried" in call.prompt_suffix()
    secret = await call.dispatch(
        "update_customer_profile",
        {"fields": {"display_name": "PAN ABCDE1234F"}},
    )
    assert secret["error"]["code"] == "pii_refused"


def test_live_deps_skip_a_missing_index_and_check_sentences(tmp_path: Path) -> None:
    deps = live_deps(CATALOG, index_dir=tmp_path, use_database=False)
    assert isinstance(deps.retriever, StubRetriever)
    assert deps.guards.input_processor is None
    assert isinstance(deps.guards.output_processor, SentenceGuard)
    assert deps.telemetry.observer is not None
    assert "move_stage" in {schema.name for schema in deps.tools.schemas()}


async def test_the_first_reply_moves_the_call_on_without_the_model() -> None:
    from pipecat.processors.aggregators.llm_context import LLMContext

    call = _call()
    events: list[tuple[str, dict[str, object]]] = []
    call.emit = lambda name, /, **payload: events.append((name, payload))
    context = LLMContext(messages=[{"role": "system", "content": "x"}])
    assert call.state.stage is StageReached.greeting

    await call.before_reply(context)

    assert call.state.stage is StageReached.discovery
    assert events == [
        (
            "stage.changed",
            {"stage": "discovery", "previous": "greeting", "card_id": None, "by": "server"},
        )
    ]
    # The tool list and the stage task now match the new stage.
    assert "list_cards" in {tool.name for tool in context.tools.standard_tools}
    assert "Answer what the caller just asked first" in str(context.messages[0]["content"])

    # A later reply does not move it again.
    await call.before_reply(context)
    assert len(events) == 1


async def test_a_discovery_question_is_not_asked_twice_when_nothing_is_saved() -> None:
    from pipecat.processors.aggregators.llm_context import LLMContext

    call = _call()
    context = LLMContext(messages=[{"role": "system", "content": "x"}])
    await call.before_reply(context)  # greeting -> discovery, first question shown
    shown = []
    for _ in range(4):
        shown.append(call._shown_question)
        await call.before_reply(context)  # the model never saved an answer
    assert len(set(shown)) == len(shown)  # a different question each turn
    assert shown[0] == "age_band"


async def test_a_saved_profile_field_reaches_the_prompt_at_once() -> None:
    from pipecat.processors.aggregators.llm_context import LLMContext

    call = _call()
    context = LLMContext(messages=[{"role": "system", "content": "x"}])
    await call.before_reply(context)
    assert "Told on this call:" not in str(context.messages[0]["content"])

    # No database in this test: the save fails, but what was said must still show.
    result = await call.dispatch(
        "update_customer_profile", {"fields": {"employment_type": "student"}}
    )
    assert result["ok"] is False
    call.refresh_prompt(context)

    prompt = str(context.messages[0]["content"])
    assert "Told on this call: employment type student" in prompt


def _move_stage(call: LiveCall):
    return next(schema for schema in call.tool_schemas() if schema.name == "move_stage")


def test_move_stage_offers_only_the_stages_legal_from_here_with_when_to_pick_each() -> None:
    call = _call()
    spec = _move_stage(call)
    offered = spec.properties["stage"]["enum"]
    assert "greeting" not in offered
    assert set(offered) == {"discovery", "recommend", "service", "explain", "wrap_up"}
    for stage in offered:
        assert f"- {stage}:" in spec.description
    assert "in the greeting stage" in spec.description
    # the stage changes, so the offer must change with it
    call.state = transition(call.state, StageReached.discovery)
    assert "discovery" not in _move_stage(call).properties["stage"]["enum"]


def test_wrap_up_has_no_move_stage() -> None:
    call = _call()
    call.state = transition(call.state, StageReached.wrap_up)
    assert "move_stage" not in _names(call)


def test_the_prompt_never_asks_the_caller_for_consent_to_be_contacted() -> None:
    from cardagent.memory.prompts import default_system_prompt

    text = default_system_prompt(CATALOG).casefold()
    assert "ask once whether" not in text
    assert "agree to be contacted" not in text
    assert "never ask whether it is fine to be contacted" in text
    assert "recommend_cards" in text and "get_card_details" in text
    assert "that you have not already said on this call" in text


def test_the_prompt_makes_the_call_so_far_the_memory_for_replies_and_tools() -> None:
    from cardagent.conversation.nodes import _NO_REPEAT
    from cardagent.memory.prompts import default_system_prompt

    text = default_system_prompt(CATALOG)
    assert "The call so far is your memory." in text
    assert "Before every reply and before every tool call, read all of it" in text
    assert "build its arguments from what is already said" in text
    assert "What you receive each turn" not in text
    assert "for your reply and for any tool call" in _NO_REPEAT
