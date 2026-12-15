"""A live call stores the person, a profile answer, a lead, and the ending."""

from __future__ import annotations

from cardagent.conversation.state import DISCLOSURES
from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.models import CallRow
from cardagent.memory.repos import CustomerRepo
from cardagent.pipeline.live import LiveCall
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import CallStartParams
from tests.integration.conftest import MemoryDatabase

CATALOG = load_catalog()


def _params() -> CallStartParams:
    return CallStartParams(
        call_id=uuid7(),
        visitor_id=uuid7(),
        phone_e164="+919876543210",
        persona_id=None,
        client_tz="Asia/Kolkata",
        remote_ip_hash="hash",
    )


async def test_live_call_stores_profile_lead_and_ending(db: MemoryDatabase) -> None:
    call = LiveCall(CATALOG, factory=db.factory)
    params = _params()
    await call.open(params)
    assert call.call_stored is True
    assert call.customer_id is not None

    saved = await call.dispatch(
        "update_customer_profile",
        {"fields": {"display_name": "Ada Sharma", "employment_type": "salaried"}},
    )
    assert saved["ok"] is True

    call.note_caller_line("Tell me about the Millennia card")  # a card must be ranked or named
    moved = await call.dispatch(
        "move_stage",
        {"stage": "explain", "card_id": "hdfc-millennia"},
    )
    assert moved["ok"] is True
    closed = await call.dispatch(
        "move_stage",
        {"stage": "close", "said": list(DISCLOSURES)},
    )
    assert closed["ok"] is True
    lead = await call.dispatch(
        "capture_lead",
        {
            "card_id": "hdfc-millennia",
            "full_name": "Ada Sharma",
            "phone": "+919876543210",
            "consent_contact": True,
        },
    )
    assert lead["ok"] is True
    assert lead["data"]["intent"] == "new_card"

    consent = await call.dispatch(
        "set_consent",
        {"recording": False, "marketing": True},
    )
    assert consent["ok"] is True
    moved = await call.dispatch("move_stage", {"stage": "wrap_up"})
    assert moved["ok"] is True
    ended = await call.dispatch("end_call", {"reason": "agent_end"})
    assert ended["ok"] is True
    await call.finish("user_hangup")

    async with db.session() as session:
        customer = await CustomerRepo(session).get(call.customer_id)
        assert customer is not None
        assert customer.profile.display_name == "Ada Sharma"
        assert customer.profile.consent_marketing is True
        row = await session.get(CallRow, params.call_id)
        assert row is not None
        assert row.customer_id == call.customer_id
        assert row.end_reason == "agent_end"
        assert row.stage_reached == "wrap_up"
        assert row.recording_consent == "declined"
        assert row.outcome == "lead_captured"
