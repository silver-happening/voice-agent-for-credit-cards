"""Alembic, repositories, consent, phone merge, and prompt memory."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import event, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.contracts.call_eval_schema import CallEval
from cardagent.contracts.call_event_schema import CallEvent
from cardagent.contracts.call_schema import Call
from cardagent.contracts.callback_schema import Callback
from cardagent.contracts.customer_fact_schema import CustomerFact
from cardagent.contracts.lead_schema import Lead
from cardagent.contracts.turn_schema import Turn
from cardagent.memory.context import load_customer_context, to_prompt
from cardagent.memory.models import (
    CallEvalRow,
    CallEventRow,
    CallRow,
    CallSummaryRow,
    CustomerFactRow,
)
from cardagent.memory.repos import (
    MERGED_EVENT_TYPE,
    CallbackRepo,
    CallRepo,
    CustomerRepo,
    EvalRepo,
    LeadRepo,
)
from cardagent.memory.summarizer import store_call_summary
from cardagent.transport.ids import uuid7
from tests.integration.conftest import MemoryDatabase
from tests.integration.db_harness import (
    EXPECTED_INDEXES,
    MEMORY_TABLES,
    admin_database_url,
    alembic_config,
    create_database,
    drop_database,
    public_indexes,
    public_tables,
    run_blocking,
    with_database,
)

# Imported for the fixture it provides to this module.
_ = admin_database_url


def test_alembic_upgrade_and_downgrade(admin_database_url: str) -> None:
    name = f"mig_{uuid.uuid4().hex[:12]}"
    url = with_database(admin_database_url, name)
    run_blocking(create_database(admin_database_url, name))
    cfg = alembic_config(url)
    try:
        from alembic import command

        command.upgrade(cfg, "head")
        tables = run_blocking(public_tables(url))
        assert isinstance(tables, set)
        assert set(MEMORY_TABLES) <= tables
        indexes = run_blocking(public_indexes(url))
        assert isinstance(indexes, set)
        assert set(EXPECTED_INDEXES) <= indexes
        command.downgrade(cfg, "base")
        remaining = run_blocking(public_tables(url))
        assert isinstance(remaining, set)
        assert not set(MEMORY_TABLES) & remaining
        command.upgrade(cfg, "head")
        restored = run_blocking(public_tables(url))
        assert isinstance(restored, set)
        assert set(MEMORY_TABLES) <= restored
    finally:
        run_blocking(drop_database(admin_database_url, name))


def _stamp(hour: int = 10) -> datetime:
    return datetime(2026, 12, 11, hour, 0, tzinfo=UTC)


def _call(customer_id: str | None, visitor_id: str, *, started: datetime | None = None) -> Call:
    payload: dict[str, object] = {
        "call_id": uuid7(),
        "visitor_id": visitor_id,
        "started_at": started or _stamp(),
        "recommended_card_ids": ["example-cashback"],
        "stage_reached": "greeting",
        "recording_consent": "unknown",
        "llm_provider": "sarvam",
        "llm_model": "sarvam-105b-conversations",
        "stt_provider": "sarvam",
        "tts_provider": "sarvam",
        "eval_status": "pending",
    }
    if customer_id is not None:
        payload["customer_id"] = customer_id
    return Call.model_validate(payload)


def _turn(call_id: str, text: str, *, index: int = 0) -> Turn:
    return Turn.model_validate(
        {
            "turn_id": uuid7(),
            "call_id": call_id,
            "index": index,
            "role": "user",
            "text": text,
            "interrupted": False,
            "started_at": _stamp(),
            "ended_at": _stamp() + timedelta(seconds=4),
            "metrics": {"voice_to_voice_ms": 760},
            "guardrail_flags": [],
        }
    )


async def _grant(session: AsyncSession, customer_id: str, **fields: object) -> None:
    payload = {"consent_data_storage": True, **fields}
    await CustomerRepo(session).merge_profile(customer_id, payload, "stated", None)


async def test_repositories_round_trip(db: MemoryDatabase) -> None:
    async with db.session() as session:
        customer = await CustomerRepo(session).get_or_create_by_visitor(uuid7(), "persona-meera")
        again = await CustomerRepo(session).get_or_create_by_visitor(
            customer.visitor_id or "",
            "other-persona",
        )
        assert again.id == customer.id
        assert again.persona_id == "persona-meera"
        await _grant(session, customer.id, display_name="Meera", employment_type="salaried")
        stored = await CustomerRepo(session).get(customer.id)
        assert stored is not None
        assert stored.consent_data_storage is True
        assert stored.display_name == "Meera"
        assert stored.profile.employment_type is not None
        assert stored.profile.employment_type.value == "salaried"

        call = await CallRepo(session).create(_call(customer.id, customer.visitor_id or ""))
        assert call.customer_id == customer.id
        turn = await CallRepo(session).add_turn(_turn(call.call_id, "What is the annual fee?"))
        assert turn.metrics is not None
        assert turn.metrics.voice_to_voice_ms == 760
        event = CallEvent.model_validate(
            {
                "event_id": uuid7(),
                "call_id": call.call_id,
                "ts": _stamp().isoformat().replace("+00:00", "Z"),
                "type": "call.started",
                "payload": {"visitor_id": customer.visitor_id, "customer_id": customer.id},
            }
        )
        assert await CallRepo(session).add_events([event]) == 1
        finished = await CallRepo(session).finish(
            call.call_id,
            "agent_end",
            "info_only",
            "wrap_up",
        )
        assert finished.eval_status.value == "pending"
        assert finished.ended_at is not None

        claimed = await CallRepo(session).pending_evals(5)
        assert [item.call_id for item in claimed] == [call.call_id]
        assert claimed[0].eval_status.value == "running"
        assert await CallRepo(session).pending_evals(5) == []

        lead = Lead.model_validate(
            {
                "lead_id": uuid7(),
                "customer_id": customer.id,
                "call_id": call.call_id,
                "card_id": "example-cashback",
                "full_name": "Meera Rao",
                "phone_e164": "+919876543210",
                "email": "meera@example.com",
                "city": "Bengaluru",
                "consent_contact": True,
                "consent_terms_disclosed": True,
                "intent": "new_card",
                "status": "new",
                "created_at": _stamp(),
            }
        )
        first_lead = await LeadRepo(session).create_idempotent(lead)
        duplicate = lead.model_copy(update={"lead_id": uuid7(), "full_name": "Someone Else"})
        second_lead = await LeadRepo(session).create_idempotent(duplicate)
        assert second_lead.lead_id == first_lead.lead_id
        assert second_lead.full_name == "Meera Rao"

        callback = Callback.model_validate(
            {
                "callback_id": uuid7(),
                "customer_id": customer.id,
                "call_id": call.call_id,
                "phone_e164": "+919876543210",
                "scheduled_for": _stamp() + timedelta(days=1),
                "timezone": "Asia/Kolkata",
                "topic": "annual fee",
                "status": "scheduled",
                "created_at": _stamp(),
            }
        )
        stored_callback = await CallbackRepo(session).create(callback)
        assert stored_callback.callback_id == callback.callback_id

        evaluation = _evaluation(call.call_id)
        await EvalRepo(session).upsert(evaluation)
        revised = evaluation.model_copy(
            update={
                "latency": evaluation.latency.model_copy(update={"v2v_p50": 800, "v2v_p95": 1200}),
                "compliance": evaluation.compliance.model_copy(
                    update={"passed": True, "violations": []}
                ),
            }
        )
        await EvalRepo(session).upsert(revised)
        row = await session.get(CallEvalRow, call.call_id)
        assert row is not None
        assert row.v2v_p50 == 800
        assert row.v2v_p95 == 1200
        assert row.fact_accuracy == pytest.approx(0.75)
        assert row.compliance_passed is True
        assert row.needs_discovery is None
        assert row.recommendation_fit == 5
        assert row.objection_handling is None
        assert row.clarity_brevity == 4
        assert row.tone_empathy == 5
        assert row.goal_progress == 4
        assert row.language_match == 5
        assert row.outcome == "lead_captured"
        assert row.document["evaluator_version"] == "1.0.0"
        await session.commit()


async def test_pending_evals_skip_locked(db: MemoryDatabase) -> None:
    async with db.session() as setup:
        customer = await CustomerRepo(setup).get_or_create_by_visitor(uuid7())
        await _grant(setup, customer.id)
        visitor = customer.visitor_id or ""
        first = await CallRepo(setup).create(_call(customer.id, visitor, started=_stamp(9)))
        second = await CallRepo(setup).create(_call(customer.id, visitor, started=_stamp(11)))
        await CallRepo(setup).finish(first.call_id, "user_hangup", "dropped", "greeting")
        await CallRepo(setup).finish(second.call_id, "user_hangup", "dropped", "greeting")
        await setup.commit()
        first_id, second_id = first.call_id, second.call_id

    async with db.session() as holder:
        await holder.execute(select(func.now()))
        claimed = await CallRepo(holder).pending_evals(1)
        assert len(claimed) == 1
        async with db.session() as other:
            await other.execute(select(func.set_config("lock_timeout", "2s", True)))
            other_claimed = await CallRepo(other).pending_evals(1)
        assert len(other_claimed) == 1
        assert {claimed[0].call_id, other_claimed[0].call_id} == {first_id, second_id}
        await holder.rollback()


async def test_merge_by_phone_keeps_the_older_customer(db: MemoryDatabase) -> None:
    async with db.session() as session:
        older = await CustomerRepo(session).get_or_create_by_visitor(uuid7())
        await _grant(session, older.id, phone_e164="+919812345678", display_name="Older")
        await asyncio.sleep(0.01)
        current_visitor = uuid7()
        current = await CustomerRepo(session).get_or_create_by_visitor(current_visitor)
        await _grant(session, current.id, display_name="Current")
        call = await CallRepo(session).create(_call(current.id, current_visitor))
        merged = await CustomerRepo(session).merge_profile(
            current.id,
            {"phone_e164": "+919812345678"},
            "stated",
            call.call_id,
        )
        assert merged.id == older.id
        assert merged.phone_e164 == "+919812345678"
        found = await CustomerRepo(session).get_or_create_by_visitor(current_visitor)
        assert found.id == older.id
        assert await CustomerRepo(session).get(current.id) is None
        stored_call = await session.get(CallRow, call.call_id)
        assert stored_call is not None
        assert stored_call.customer_id == older.id
        events = list(
            await session.scalars(
                select(CallEventRow).where(CallEventRow.event_type == MERGED_EVENT_TYPE)
            )
        )
        assert len(events) == 1
        assert events[0].payload["from_customer_id"] == current.id
        assert events[0].payload["into_customer_id"] == older.id
        assert events[0].payload["visitor_id"] == current_visitor
        await session.commit()


async def test_declined_storage_writes_no_facts(db: MemoryDatabase) -> None:
    async with db.session() as session:
        customer = await CustomerRepo(session).get_or_create_by_visitor(uuid7())
        visitor = customer.visitor_id or ""
        call = await CallRepo(session).create(_call(customer.id, visitor))
        assert call.customer_id is None
        declined = await CustomerRepo(session).merge_profile(
            customer.id,
            {
                "consent_data_storage": False,
                "display_name": "Secret Name",
                "phone_e164": "+919876543210",
                "employment_type": "salaried",
            },
            "stated",
            call.call_id,
        )
        assert declined.consent_data_storage is False
        assert declined.display_name is None
        assert declined.phone_e164 is None
        assert declined.profile.employment_type is None
        added = await CustomerRepo(session).add_facts(
            customer.id,
            [
                CustomerFact.model_validate(
                    {
                        "key": "city",
                        "value": "Bengaluru",
                        "source": "stated",
                        "confidence": 1,
                        "call_id": call.call_id,
                        "created_at": _stamp(),
                    }
                )
            ],
        )
        assert added == []
        turn = await CallRepo(session).add_turn(
            _turn(call.call_id, "My number is +919876543210 and my email is ada@example.com")
        )
        assert "+919876543210" not in turn.text
        assert "ada@example.com" not in turn.text
        assert "******3210" in turn.text
        assert "[redacted-email]" in turn.text
        await store_call_summary(
            session,
            call.call_id,
            customer.id,
            {
                "summary": "Caller shared +919876543210 and asked about fees.",
                "facts_extracted": [{"key": "city", "value": "Bengaluru", "confidence": 0.9}],
                "next_step": "Call +919876543210 tomorrow",
            },
        )
        count = await session.scalar(select(func.count()).select_from(CustomerFactRow))
        assert count == 0
        summary = await session.get(CallSummaryRow, call.call_id)
        assert summary is not None
        assert summary.facts_extracted == []
        assert "+919876543210" not in summary.summary
        assert summary.next_step is not None
        assert "+919876543210" not in summary.next_step
        stored_call = await session.get(CallRow, call.call_id)
        assert stored_call is not None
        assert stored_call.customer_id is None
        await session.commit()


async def test_previous_summary_is_in_the_prompt(db: MemoryDatabase) -> None:
    async with db.session() as session:
        customer = await CustomerRepo(session).get_or_create_by_phone(
            "9876543210",
            uuid7(),
            "persona-meera",
        )
        visitor = customer.visitor_id or ""
        await _grant(session, customer.id, display_name="Meera")
        started = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
        call = await CallRepo(session).create(_call(customer.id, visitor, started=started))
        await store_call_summary(
            session,
            call.call_id,
            customer.id,
            {
                "summary": "Discussed the Millennia annual fee.",
                "facts_extracted": [{"key": "city", "value": "Bengaluru", "confidence": 1}],
                "next_step": "Send the fee sheet",
            },
        )
        await CallbackRepo(session).create(
            Callback.model_validate(
                {
                    "callback_id": uuid7(),
                    "customer_id": customer.id,
                    "call_id": call.call_id,
                    "phone_e164": "+919876543210",
                    "scheduled_for": "2026-12-15T11:30:00Z",
                    "timezone": "Asia/Kolkata",
                    "topic": "annual fee",
                    "status": "scheduled",
                    "created_at": started,
                }
            )
        )
        await session.commit()

    statements: list[str] = []

    def _capture(
        conn: object,
        cursor: object,
        statement: str,
        parameters: object,
        context: object,
        executemany: bool,
    ) -> None:
        del conn, cursor, parameters, context, executemany
        statements.append(statement)

    event.listen(db.engine.sync_engine, "before_cursor_execute", _capture)
    try:
        async with db.session() as session:
            loaded = await load_customer_context(session, "9876543210", "persona-meera")
    finally:
        event.remove(db.engine.sync_engine, "before_cursor_execute", _capture)

    context_queries = [item for item in statements if "customer_facts" in item.lower()]
    assert len(context_queries) == 1
    prompt = to_prompt(loaded)
    assert "Discussed the Millennia annual fee." in prompt
    assert "Last call (2026-12-01)" in prompt
    assert "city Bengaluru" in prompt
    assert "Pending: callback on 2026-12-15 11:30 UTC" in prompt
    assert prompt == (
        "What we know about this customer: Meera, city Bengaluru; "
        "Last call (2026-12-01): Discussed the Millennia annual fee.; "
        "Pending: callback on 2026-12-15 11:30 UTC"
    )

    async with db.session() as session:
        other = await load_customer_context(session, "9123456789")
    assert "Millennia" not in to_prompt(other)


def _evaluation(call_id: str) -> CallEval:
    return CallEval.model_validate(
        {
            "call_id": call_id,
            "evaluator_version": "1.0.0",
            "scores": {
                "needs_discovery": None,
                "recommendation_fit": 5,
                "objection_handling": None,
                "clarity_brevity": 4,
                "tone_empathy": 5,
                "goal_progress": 4,
                "language_match": 5,
            },
            "fact_accuracy": {
                "claims_total": 4,
                "claims_correct": 3,
                "mismatches": [
                    {
                        "turn_index": 1,
                        "claim": "annual fee is five hundred",
                        "expected": "499",
                        "source": "deterministic",
                    }
                ],
            },
            "compliance": {
                "passed": False,
                "violations": [
                    {
                        "rule_id": "example.missing_disclosure",
                        "turn_index": 1,
                        "detail": "Interest rate was not stated before the lead.",
                    }
                ],
            },
            "latency": {
                "v2v_p50": 760,
                "v2v_p95": 1100,
                "llm_ttft_p50": 190,
                "stt_p50": 220,
                "tts_ttfb_p50": 160,
            },
            "interruptions": {"count": 1, "false_barge_ins": 0},
            "outcome": "lead_captured",
            "judge_rationale": "Stored by the memory test.",
            "created_at": "2026-12-11T08:36:00Z",
        }
    )


async def test_same_phone_is_one_customer(db: MemoryDatabase) -> None:
    async with db.session() as session:
        repo = CustomerRepo(session)
        first = await repo.get_or_create_by_phone("98765 43210", uuid7())
        second = await repo.get_or_create_by_phone("+91 9876543210", uuid7())
        assert second.id == first.id
        assert second.phone_e164 == "+919876543210"
        found = await repo.find_by_phone("09876543210")
        assert found is not None
        assert found.id == first.id
