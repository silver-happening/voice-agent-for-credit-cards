"""Test callers load their record, and tool and stage steps are stored."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from pipecat.processors.aggregators.llm_context import LLMContext
from sqlalchemy import select

from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.models import CallEventRow, CustomerFactRow
from cardagent.memory.personas import list_personas
from cardagent.pipeline.live import LiveCall
from cardagent.telemetry import TimingTelemetry
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import CallStartParams
from tests.integration.conftest import MemoryDatabase

CATALOG = load_catalog()


def _params(persona_id: str | None) -> CallStartParams:
    return CallStartParams(
        call_id=uuid7(),
        visitor_id=uuid7(),
        phone_e164="+919876543210",
        persona_id=persona_id,
        client_tz="Asia/Kolkata",
        remote_ip_hash="hash",
    )


async def test_the_table_fills_from_the_seed_file(db: MemoryDatabase) -> None:
    async with db.session() as session:
        rows = await list_personas(session)
    assert len(rows) == 19
    assert rows[0]["persona_id"] == "online-shopper"


async def test_a_persona_call_loads_that_record_and_resets_facts(db: MemoryDatabase) -> None:
    first = LiveCall(CATALOG, factory=db.factory)
    await first.open(_params("returning-caller"))
    assert "Kabir Singh" in first.memory_text
    assert "HDFC Millennia" in first.memory_text
    assert first.customer_id is not None

    async with db.session() as session:
        session.add(
            CustomerFactRow(
                id=uuid7(),
                customer_id=first.customer_id,
                key="city",
                value="Pune",
                source="test",
                confidence=1.0,
                call_id=first.params.call_id if first.params else None,
            )
        )
        await session.commit()

    second = LiveCall(CATALOG, factory=db.factory)
    await second.open(_params("returning-caller"))
    assert second.customer_id == first.customer_id
    assert "Pune" not in second.memory_text
    assert second.greeting_line is not None
    # The persona has an upgrade offer, which outranks the "Last time" line.
    assert second.greeting_line == "There is an offer on your record."


async def test_an_unknown_persona_falls_back_to_the_typed_number(db: MemoryDatabase) -> None:
    live = LiveCall(CATALOG, factory=db.factory)
    await live.open(_params("no-such-persona"))
    assert live.call_stored is True
    assert "nothing" in live.memory_text


async def test_tool_and_stage_steps_are_stored_in_order(db: MemoryDatabase) -> None:
    live = LiveCall(CATALOG, factory=db.factory)
    params = _params(None)
    await live.open(params)
    timing = TimingTelemetry()
    timing.bind(params.call_id, db.factory)
    live.emit = timing.emit

    results: list[dict[str, Any]] = []

    async def done(result: dict[str, Any]) -> None:
        results.append(result)

    live.note_caller_line("Tell me about the Millennia card")  # a card must be ranked or named
    call = SimpleNamespace(
        function_name="move_stage",
        arguments={"stage": "explain", "card_id": "hdfc-millennia"},
        context=LLMContext(messages=[{"role": "system", "content": "x"}]),
        result_callback=done,
        pipeline_worker=None,
    )
    await live.handle(call)  # type: ignore[arg-type]
    await timing.sink.flush()

    assert results and results[0]["ok"] is True
    async with db.session() as session:
        rows = list(
            await session.scalars(
                select(CallEventRow)
                .where(CallEventRow.call_id == params.call_id)
                .order_by(CallEventRow.ts)
            )
        )
    kinds = [row.event_type for row in rows]
    assert kinds == ["tool.called", "tool.result", "stage.changed"]
    assert rows[0].payload["name"] == "move_stage"
    assert rows[2].payload["stage"] == "explain"
    assert rows[2].payload["previous"] == "greeting"


async def test_forward_request_stores_documents_and_never_needs_a_phone(
    db: MemoryDatabase,
) -> None:
    live = LiveCall(CATALOG, factory=db.factory)
    params = _params("online-shopper")
    await live.open(params)
    refused = await live.dispatch(
        "forward_request",
        {"kind": "credit_limit", "summary": "Asked what limit she would get."},
    )
    assert refused["ok"] is False
    assert refused["error"]["code"] == "consent_contact_required"

    sent = await live.dispatch(
        "forward_request",
        {
            "kind": "credit_limit",
            "summary": "Asked what limit she would get.",
            "email": "ananya@example.com",
            "consent_contact": True,
        },
    )
    assert sent["ok"] is True
    assert sent["data"]["queue"] == "credit_review"
    assert any("Identity proof" in item for item in sent["data"]["documents"])
    again = await live.dispatch(
        "forward_request",
        {"kind": "credit_limit", "summary": "Same.", "consent_contact": True},
    )
    assert again["data"]["duplicate"] is True

    from cardagent.api.handoffs import read_handoffs

    async with db.session() as session:
        rows = await read_handoffs(session, call_id=params.call_id)
    assert [row["kind"] for row in rows] == ["credit_limit"]
    assert rows[0]["phone_e164"] == "+919000000001"
