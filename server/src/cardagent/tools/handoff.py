"""Pass a request on to a person.

One record type covers every case the agent cannot finish on the call: a
card application, a callback, a credit-limit review, an eligibility check, an
upgrade or second-card request, a service request, a complaint, a figure that
is not published, a fee-waiver request, a request for a person, and a privacy
request. The agent never promises an outcome or a date. Nothing is sent to
HDFC Bank. The request is recorded for a person to pick up.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.contracts.customer_profile_schema import CustomerProfile
from cardagent.knowledge.catalog import Catalog
from cardagent.memory.models import HandoffRow
from cardagent.memory.repos import CustomerRepo
from cardagent.tools.saves import contains_secret
from cardagent.transport.ids import uuid7

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_TEXT_LIMIT = 600


@dataclass(frozen=True)
class HandoffKind:
    queue: str
    label: str
    needs_contact_consent: bool = True
    needs_documents: bool = False
    needs_card: bool = False


# apply and callback are saved by capture_lead and schedule_callback. The rest
# come through forward_request.
KINDS: dict[str, HandoffKind] = {
    "apply": HandoffKind("sales", "Card application", needs_documents=True, needs_card=True),
    "callback": HandoffKind("sales", "Callback"),
    "credit_limit": HandoffKind("credit_review", "Credit limit review", needs_documents=True),
    "eligibility_review": HandoffKind("credit_review", "Eligibility check", needs_documents=True),
    "upgrade_or_second_card": HandoffKind("sales", "Upgrade or second card", needs_documents=True),
    "service_request": HandoffKind("servicing", "Service request"),
    "complaint": HandoffKind("grievance", "Complaint"),
    "unpublished_figure": HandoffKind("servicing", "Figure a specialist must confirm"),
    "fee_waiver": HandoffKind("sales", "Fee waiver or discount request"),
    "human_request": HandoffKind("servicing", "Caller asked for a person"),
    "privacy_request": HandoffKind("privacy", "Privacy request", needs_contact_consent=False),
}
FORWARD_KINDS = tuple(kind for kind in KINDS if kind not in {"apply", "callback"})
QUEUES = ("sales", "credit_review", "servicing", "grievance", "privacy")

_IDENTITY = "Identity proof (passport, Aadhaar, voter ID, driving licence or PAN card)"
_ADDRESS = "Address proof (utility bill, rental agreement, passport, Aadhaar or voter ID)"
_SALARIED = "Income proof: recent salary slips, Form 16 or bank statements"
_SELF_EMPLOYED = "Income proof: latest income-tax return or bank statements"
_OTHER_INCOME = "Income documents: a specialist will say which apply to your situation"
_ON_FILE = "Your KYC and address are already with the bank, so these may not be needed again"


def required_documents(profile: CustomerProfile | None) -> list[str]:
    """Documents to name in the email. Names only: this call never collects any."""
    if profile is not None and profile.holds_hdfc_card:
        return [_ON_FILE, "A specialist will confirm anything else that is needed"]
    employment = profile.employment_type.value if profile and profile.employment_type else None
    if employment == "salaried":
        income = _SALARIED
    elif employment == "self_employed":
        income = _SELF_EMPLOYED
    else:
        income = _OTHER_INCOME
    return [_IDENTITY, _ADDRESS, income]


def queue_for(kind: str) -> str:
    return KINDS[kind].queue


def _clean(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    text = " ".join(value.split())
    return text[:_TEXT_LIMIT] if text else None


async def record_handoff(
    session: AsyncSession,
    *,
    customer_id: str,
    call_id: str,
    kind: str,
    summary: str,
    caller_question: str | None = None,
    card_id: str | None = None,
    phone: str | None = None,
    email: str | None = None,
    consent_contact: bool = True,
    preferred_time_text: str | None = None,
    profile: CustomerProfile | None = None,
) -> dict[str, Any]:
    """Store one handoff. A repeat of the same kind and card on a call returns the first."""
    spec = KINDS[kind]
    existing = await session.scalar(
        select(HandoffRow).where(
            HandoffRow.call_id == call_id,
            HandoffRow.kind == kind,
            HandoffRow.card_id.is_(card_id) if card_id is None else HandoffRow.card_id == card_id,
        )
    )
    if existing is not None:
        return {"ok": True, "data": _data(existing, duplicate=True)}
    row = HandoffRow(
        id=uuid7(),
        call_id=call_id,
        customer_id=customer_id,
        kind=kind,
        queue=spec.queue,
        card_id=card_id,
        summary=summary,
        caller_question=caller_question,
        documents=required_documents(profile) if spec.needs_documents else [],
        phone_e164=phone,
        email=email,
        consent_contact=consent_contact,
        preferred_time_text=preferred_time_text,
        status="new",
        created_at=datetime.now(UTC),
    )
    session.add(row)
    await session.flush()
    return {"ok": True, "data": _data(row, duplicate=False)}


def _data(row: HandoffRow, *, duplicate: bool) -> dict[str, Any]:
    return {
        "handoff_id": row.id,
        "kind": row.kind,
        "queue": row.queue,
        "card_id": row.card_id,
        "documents": list(row.documents),
        "email": row.email,
        "status": row.status,
        "duplicate": duplicate,
        "next_step": (
            "Tell the caller a specialist will contact them. "
            "Do not promise an outcome, a limit, or a date."
        ),
    }


async def forward_request(
    session: AsyncSession,
    *,
    customer_id: str,
    call_id: str,
    phone: str | None,
    arguments: dict[str, Any],
    catalog: Catalog,
) -> dict[str, Any]:
    """Validate a ``forward_request`` call and store it."""
    kind = arguments.get("kind")
    if not isinstance(kind, str) or kind not in FORWARD_KINDS:
        return _fail("unknown_kind", "kind must be one of: " + ", ".join(FORWARD_KINDS) + ".")
    spec = KINDS[kind]
    summary = _clean(arguments.get("summary"))
    if summary is None:
        return _fail("summary_required", "Say in one or two sentences what the caller needs.")
    question = _clean(arguments.get("caller_question"))
    email = _clean(arguments.get("email"))
    if email is not None and not _EMAIL.fullmatch(email):
        return _fail("invalid_email", "That email address does not look right. Ask again.")
    if any(contains_secret(value) for value in (summary, question, email)):
        return _fail("pii_refused", "Do not store a PAN, Aadhaar number, card number, CVV, or OTP.")
    consent = arguments.get("consent_contact") is True
    if spec.needs_contact_consent and not consent:
        return _fail(
            "consent_contact_required",
            "Ask the caller to agree to be contacted before forwarding this request.",
        )
    card_id = arguments.get("card_id")
    if card_id is not None and (not isinstance(card_id, str) or card_id not in catalog.ids()):
        return _fail("unknown_card", "Name a card from the catalog, or leave card_id out.")
    if spec.needs_card and card_id is None:
        return _fail("card_required", "Say which card this is about.")
    customer = await CustomerRepo(session).get(customer_id)
    if customer is None:
        return _fail("unknown_customer", "No customer exists for this call.")
    return await record_handoff(
        session,
        customer_id=customer_id,
        call_id=call_id,
        kind=kind,
        summary=summary,
        caller_question=question,
        card_id=card_id,
        phone=phone,
        email=email,
        consent_contact=consent,
        preferred_time_text=_clean(arguments.get("preferred_time_text")),
        profile=customer.profile,
    )


def _fail(code: str, message: str) -> dict[str, Any]:
    return {"ok": False, "error": {"code": code, "message_for_agent": message}}
