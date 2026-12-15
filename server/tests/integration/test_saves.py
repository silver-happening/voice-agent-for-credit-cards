"""Profile, lead, callback, consent, and hang-up writes."""

from __future__ import annotations

from datetime import UTC, datetime

from cardagent.contracts.call_schema import Call
from cardagent.memory.models import CallRow
from cardagent.memory.repos import CallRepo, CustomerRepo
from cardagent.tools.saves import (
    capture_lead,
    end_call,
    schedule_callback,
    set_consent,
    update_customer_profile,
)
from cardagent.transport.ids import uuid7
from tests.integration.conftest import MemoryDatabase

NOW = datetime(2026, 12, 12, 4, 30, tzinfo=UTC)
DISCLOSED = {"annual_fee", "interest_rate", "kfs_mitc"}


def _stamp() -> datetime:
    return datetime(2026, 12, 12, 4, 30, tzinfo=UTC)


def _call(customer_id: str, visitor_id: str) -> Call:
    return Call.model_validate(
        {
            "call_id": uuid7(),
            "customer_id": customer_id,
            "visitor_id": visitor_id,
            "started_at": _stamp(),
            "recommended_card_ids": ["hdfc-millennia"],
            "stage_reached": "close",
            "recording_consent": "unknown",
            "llm_provider": "sarvam",
            "llm_model": "sarvam-105b-conversations",
            "stt_provider": "sarvam",
            "tts_provider": "sarvam",
            "eval_status": "pending",
        }
    )


async def test_saves_write_profile_lead_callback_and_consent(db: MemoryDatabase) -> None:
    async with db.session() as session:
        customer = await CustomerRepo(session).get_or_create_by_visitor(uuid7())
        visitor = customer.visitor_id or ""
        call = await CallRepo(session).create(_call(customer.id, visitor))

        saved = await update_customer_profile(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            fields={"display_name": "Ada Sharma", "employment_type": "salaried"},
        )
        assert saved["ok"] is True
        assert saved["data"]["profile"]["display_name"] == "Ada Sharma"

        secret = await update_customer_profile(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            fields={"display_name": "PAN ABCDE1234F"},
        )
        assert secret["error"]["code"] == "pii_refused"

        early = await capture_lead(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            card_id="hdfc-millennia",
            full_name="Ada Sharma",
            phone="9876543210",
            consent_contact=True,
            disclosures_given=set(),
        )
        assert early["error"]["code"] == "disclosures_missing"

        no_contact = await capture_lead(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            card_id="hdfc-millennia",
            full_name="Ada Sharma",
            phone="+919876543210",
            consent_contact=False,
            disclosures_given=set(DISCLOSED),
        )
        assert no_contact["error"]["code"] == "consent_contact_required"

        lead = await capture_lead(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            card_id="hdfc-millennia",
            full_name="Ada Sharma",
            phone="9876543210",
            consent_contact=True,
            disclosures_given=set(DISCLOSED),
            city="Pune",
        )
        assert lead["ok"] is True
        assert lead["data"]["intent"] == "new_card"
        again = await capture_lead(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            card_id="hdfc-millennia",
            full_name="Ada Sharma",
            phone="+919876543210",
            consent_contact=True,
            disclosures_given=set(DISCLOSED),
        )
        assert again["data"]["lead_id"] == lead["data"]["lead_id"]

        callback = await schedule_callback(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            phone="+919876543210",
            preferred_time_text="kal shaam 5 baje",
            now=NOW,
        )
        assert callback["ok"] is True
        assert callback["data"]["scheduled_for_local"] == "2026-12-13 17:00"
        late = await schedule_callback(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            phone="+919876543210",
            preferred_time_text="today at 11 pm",
            now=NOW,
        )
        assert late["error"]["code"] == "outside_hours"
        garbled = await schedule_callback(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            phone="+919876543210",
            preferred_time_text="whenever, you know",
            now=NOW,
        )
        assert garbled["ok"] is True

        consent = await set_consent(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            recording=False,
            marketing=True,
        )
        assert consent["data"]["delete_buffered_audio"] is True
        assert consent["data"]["marketing"] is True
        row = await session.get(CallRow, call.call_id)
        assert row is not None
        assert row.recording_consent == "declined"

        ended = await end_call(session, call_id=call.call_id, reason="agent_end")
        assert ended["ok"] is True
        assert ended["data"]["end_reason"] == "agent_end"
        await session.commit()


async def test_open_case_is_refused_but_a_card_holder_can_apply(db: MemoryDatabase) -> None:
    async with db.session() as session:
        customer = await CustomerRepo(session).get_or_create_by_visitor(uuid7())
        visitor = customer.visitor_id or ""
        call = await CallRepo(session).create(_call(customer.id, visitor))
        await update_customer_profile(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            fields={"holds_hdfc_card": True},
        )
        refused = await capture_lead(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            card_id="hdfc-millennia",
            full_name="Ada Sharma",
            phone="+919876543210",
            consent_contact=True,
            disclosures_given=set(DISCLOSED),
        )
        assert refused["ok"] is True
        await update_customer_profile(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            fields={
                "open_case": {"type": "complaint", "summary": "Fee charged twice"},
            },
        )
        complaint = await capture_lead(
            session,
            customer_id=customer.id,
            call_id=call.call_id,
            card_id="hdfc-millennia",
            full_name="Ada Sharma",
            phone="+919876543210",
            consent_contact=True,
            disclosures_given=set(DISCLOSED),
        )
        assert complaint["error"]["code"] == "service_call"
        await session.commit()
