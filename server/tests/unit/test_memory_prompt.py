"""Snapshot and bounds for the customer-memory prompt."""

from __future__ import annotations

from datetime import UTC, datetime

import tiktoken

from cardagent.contracts.callback_schema import Callback
from cardagent.contracts.customer_fact_schema import CustomerFact
from cardagent.contracts.customer_profile_schema import (
    CustomerProfile,
    EmploymentType,
    IncomeBandAnnual,
)
from cardagent.memory.context import CustomerContext, StoredSummary, empty_context, to_prompt
from cardagent.memory.pii import redact_pii
from cardagent.memory.repos import Customer
from cardagent.memory.summarizer import require_summary, summary_word_count

SNAPSHOT = (
    "What we know about this customer: Meera, salaried, income 6-12L, "
    "city Bengaluru; Last call (2026-12-01): Discussed the Millennia annual fee.; "
    "Pending: callback on 2026-12-15 11:30 UTC"
)


def _customer() -> Customer:
    now = datetime(2026, 12, 1, tzinfo=UTC)
    profile = CustomerProfile.model_validate(
        {
            "customer_id": "01936b8e-7c1a-7d2e-8b3c-4d5e6f708192",
            "visitor_id": "01936b8e-7c1a-7d2f-9b3c-4d5e6f708193",
            "display_name": "Meera",
            "employment_type": EmploymentType.salaried.value,
            "income_band_annual": IncomeBandAnnual.field_6_12L.value,
            "source": "empty",
            "holds_hdfc_card": False,
            "consent_data_storage": True,
            "updated_at": now,
        }
    )
    return Customer(
        id=profile.customer_id,
        visitor_id=profile.visitor_id,
        persona_id=None,
        display_name="Meera",
        phone_e164=None,
        email=None,
        profile=profile,
        consent_data_storage=True,
        created_at=now,
        updated_at=now,
    )


def _context() -> CustomerContext:
    customer = _customer()
    return CustomerContext(
        customer=customer,
        profile=customer.profile,
        facts=[
            CustomerFact.model_validate(
                {
                    "key": "city",
                    "value": "Bengaluru",
                    "source": "stated",
                    "confidence": 1,
                    "created_at": "2026-12-01T10:00:00Z",
                }
            )
        ],
        last_summaries=[
            StoredSummary(
                call_id="01936b8e-8a10-7e21-9c4d-5e6f708192a3",
                customer_id=customer.id,
                summary="Discussed the Millennia annual fee.",
                facts_extracted=[],
                next_step=None,
                started_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
            )
        ],
        open_leads=[],
        open_callbacks=[
            Callback.model_validate(
                {
                    "callback_id": "01936b8e-8a10-7e23-8c4d-5e6f708192a5",
                    "customer_id": customer.id,
                    "call_id": "01936b8e-8a10-7e21-9c4d-5e6f708192a3",
                    "phone_e164": "+919876543210",
                    "scheduled_for": "2026-12-15T11:30:00Z",
                    "timezone": "Asia/Kolkata",
                    "topic": "annual fee",
                    "status": "scheduled",
                    "created_at": "2026-12-01T10:05:00Z",
                }
            )
        ],
    )


def test_to_prompt_snapshot() -> None:
    assert to_prompt(_context()) == SNAPSHOT
    assert to_prompt(empty_context()) == "What we know about this customer: nothing yet."


def test_to_prompt_stays_within_250_tokens() -> None:
    ctx = _context()
    ctx.last_summaries[0] = StoredSummary(
        call_id=ctx.last_summaries[0].call_id,
        customer_id=ctx.last_summaries[0].customer_id,
        summary="fee " * 2000,
        facts_extracted=[],
        next_step=None,
        started_at=ctx.last_summaries[0].started_at,
    )
    rendered = to_prompt(ctx)
    encoding = tiktoken.get_encoding("cl100k_base")
    assert len(encoding.encode(rendered)) <= 250
    assert rendered.startswith("What we know about this customer:")


def test_summary_rejects_more_than_60_words() -> None:
    require_summary("word " * 60)
    try:
        require_summary("word " * 61)
    except ValueError as exc:
        assert "60" in str(exc)
    else:
        raise AssertionError("61 words were accepted")
    assert summary_word_count("one two") == 2


def test_redact_pii_masks_contact_details() -> None:
    raw = "Call +919876543210 or ada@example.com about ABCDE1234F and 4111111111111111."
    masked = redact_pii(raw)
    assert "+919876543210" not in masked
    assert "******3210" in masked
    assert "ada@example.com" not in masked
    assert "[redacted-email]" in masked
    assert "ABCDE1234F" not in masked
    assert "[redacted-pan]" in masked
    assert "4111111111111111" not in masked
    assert "[redacted-card]" in masked
    assert redact_pii("Aadhaar 1234 5678 9012") == "Aadhaar [redacted-aadhaar]"
