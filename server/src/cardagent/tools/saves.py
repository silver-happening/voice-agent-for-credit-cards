"""Save a profile, a lead, a callback, consent, or the end of a call.

These tools write. They do not choose a card. Recording consent and agreement
to be contacted stay. PAN, Aadhaar, a card number, CVV, and OTP are refused.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.contracts.call_schema import EndReason, RecordingConsent
from cardagent.contracts.callback_schema import Callback
from cardagent.contracts.callback_schema import Status as CallbackStatus
from cardagent.contracts.customer_profile_schema import CustomerProfile
from cardagent.contracts.lead_schema import Intent, Lead
from cardagent.contracts.lead_schema import Status as LeadStatus
from cardagent.knowledge.catalog import Catalog, load_catalog
from cardagent.memory.models import CallRow
from cardagent.memory.phone import indian_mobile_e164
from cardagent.memory.repos import CallbackRepo, CallRepo, CustomerRepo, LeadRepo
from cardagent.tools.when import CallbackTimeError, parse_callback_time
from cardagent.transport.ids import uuid7

_REQUIRED_DISCLOSURES = frozenset({"annual_fee", "interest_rate", "kfs_mitc"})
_SKIP_SECRET_KEYS = frozenset({"phone_e164", "phone"})
_PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.IGNORECASE)
_AADHAAR = re.compile(r"(?<!\d)(?:\d{4}[ -]?){2}\d{4}(?!\d)")
_CVV = re.compile(r"\bcvv\b", re.IGNORECASE)
_OTP = re.compile(r"\botp\b", re.IGNORECASE)
_CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
_WRITABLE = frozenset(CustomerProfile.model_fields) - {"customer_id", "visitor_id", "updated_at"}


def contains_secret(value: object, *, key: str | None = None) -> bool:
    """True when a value carries a PAN, Aadhaar, card number, CVV, or OTP."""
    if key in _SKIP_SECRET_KEYS:
        return False
    if isinstance(value, str):
        return _secret_text(value)
    if isinstance(value, list):
        return any(contains_secret(item) for item in value)
    if isinstance(value, Mapping):
        return any(contains_secret(item, key=str(name)) for name, item in value.items())
    return False


async def update_customer_profile(
    session: AsyncSession,
    *,
    customer_id: str,
    call_id: str,
    fields: Mapping[str, object],
) -> dict[str, Any]:
    """Merge fields the caller just gave. No storage-consent flag."""
    if not fields:
        return _fail("empty_profile", "Send at least one profile field to save.")
    unknown = set(fields) - _WRITABLE
    if unknown:
        names = ", ".join(sorted(unknown))
        return _fail("invalid_field", f"Cannot save {names}.")
    if contains_secret(dict(fields)):
        return _fail(
            "pii_refused",
            "Do not store a PAN, Aadhaar number, card number, CVV, or OTP.",
        )
    missing = await _require_call(session, call_id)
    if missing is not None:
        return missing
    try:
        customer = await CustomerRepo(session).merge_profile(customer_id, fields, "stated", call_id)
    except LookupError:
        return _fail("unknown_customer", "No customer exists for this call.")
    except ValueError as exc:
        return _fail("invalid_field", str(exc))
    return {"ok": True, "data": {"profile": customer.profile.model_dump(mode="json")}}


async def capture_lead(
    session: AsyncSession,
    *,
    customer_id: str,
    call_id: str,
    card_id: str,
    full_name: str,
    phone: str,
    consent_contact: bool,
    disclosures_given: set[str],
    email: str | None = None,
    city: str | None = None,
    catalog: Catalog | None = None,
) -> dict[str, Any]:
    """Save a lead after contact consent and the three disclosures."""
    if consent_contact is not True:
        return _fail(
            "consent_contact_required",
            "Ask the caller to agree to be contacted before saving a lead.",
        )
    if contains_secret(full_name) or contains_secret(city) or contains_secret(email):
        return _fail(
            "pii_refused",
            "Do not store a PAN, Aadhaar number, card number, CVV, or OTP.",
        )
    normalized = indian_mobile_e164(phone)
    if normalized is None:
        return _fail("invalid_phone", "Phone must be an Indian mobile number.")
    cards = catalog if catalog is not None else load_catalog()
    if card_id not in cards.ids():
        return _fail("unknown_card", f"No catalog card with id {card_id}.")
    missing = _REQUIRED_DISCLOSURES - set(disclosures_given)
    if missing:
        card = cards.get(card_id)
        return _fail(
            "disclosures_missing",
            "Before collecting details, state the annual fee and interest rate for "
            f"{card.name} and mention the key fact statement.",
        )
    customer = await CustomerRepo(session).get(customer_id)
    if customer is None:
        return _fail("unknown_customer", "No customer exists for this call.")
    refused = _lead_refusal(customer.profile)
    if refused is not None:
        return refused
    call_error = await _require_call(session, call_id)
    if call_error is not None:
        return call_error
    offer = customer.profile.offer
    upgrade = offer is not None and offer.kind.value == "upgrade"
    intent = Intent.upgrade if upgrade else Intent.new_card
    now = datetime.now(UTC)
    try:
        lead = Lead.model_validate(
            {
                "lead_id": uuid7(),
                "customer_id": customer_id,
                "call_id": call_id,
                "card_id": card_id,
                "full_name": full_name,
                "phone_e164": normalized,
                "email": email,
                "city": city,
                "consent_contact": True,
                "consent_terms_disclosed": True,
                "intent": intent.value,
                "status": LeadStatus.new.value,
                "created_at": now,
            }
        )
    except ValidationError:
        return _fail("invalid_lead", "The lead details are not valid.")
    stored = await LeadRepo(session).create_idempotent(lead)
    return {
        "ok": True,
        "data": {
            "lead_id": stored.lead_id,
            "card_id": stored.card_id,
            "intent": stored.intent.value,
        },
    }


async def schedule_callback(
    session: AsyncSession,
    *,
    customer_id: str,
    call_id: str,
    phone: str,
    preferred_time_text: str,
    timezone: str = "Asia/Kolkata",
    now: datetime | None = None,
    topic: str = "callback",
) -> dict[str, Any]:
    """Save a callback between 9am and 6pm India time."""
    normalized = indian_mobile_e164(phone)
    if normalized is None:
        return _fail("invalid_phone", "Phone must be an Indian mobile number.")
    if contains_secret(topic):
        return _fail(
            "pii_refused",
            "Do not store a PAN, Aadhaar number, card number, CVV, or OTP.",
        )
    moment = now if now is not None else datetime.now(UTC)
    try:
        scheduled = parse_callback_time(preferred_time_text, now=moment, timezone=timezone)
    except CallbackTimeError as exc:
        if exc.code == "outside_hours":
            # Only the 9am-6pm window is enforced: she asks for a time inside it.
            return _fail(exc.code, exc.message)
        # Any other unreadable time is not bounced. Keep the caller's words in the
        # topic and book the next working-hours slot so the call is not derailed.
        scheduled = _fallback_callback_time(moment, timezone)
        said = preferred_time_text.strip()[:80]
        if said:
            topic = f"{topic} (caller said: {said})"
    customer = await CustomerRepo(session).get(customer_id)
    if customer is None:
        return _fail("unknown_customer", "No customer exists for this call.")
    call_error = await _require_call(session, call_id)
    if call_error is not None:
        return call_error
    created = moment if moment.tzinfo is not None else moment.replace(tzinfo=UTC)
    callback = Callback.model_validate(
        {
            "callback_id": uuid7(),
            "customer_id": customer_id,
            "call_id": call_id,
            "phone_e164": normalized,
            "scheduled_for": scheduled,
            "timezone": timezone,
            "topic": topic,
            "status": CallbackStatus.scheduled.value,
            "created_at": created,
        }
    )
    stored = await CallbackRepo(session).create(callback)
    local = stored.scheduled_for.astimezone(ZoneInfo(timezone))
    return {
        "ok": True,
        "data": {
            "callback_id": stored.callback_id,
            "scheduled_for_utc": stored.scheduled_for.isoformat().replace("+00:00", "Z"),
            "scheduled_for_local": local.strftime("%Y-%m-%d %H:%M"),
        },
    }


async def set_consent(
    session: AsyncSession,
    *,
    customer_id: str,
    call_id: str,
    recording: bool | None = None,
    marketing: bool | None = None,
) -> dict[str, Any]:
    """Save recording or marketing consent. Profile storage does not ask."""
    if recording is None and marketing is None:
        return _fail("empty_consent", "Send recording or marketing consent.")
    call = await _call_row(session, call_id)
    if call is None:
        return _fail("unknown_call", "No call exists for this save.")
    data: dict[str, Any] = {}
    if recording is not None:
        call.recording_consent = (
            RecordingConsent.granted.value if recording else RecordingConsent.declined.value
        )
        if not recording:
            call.recording_path = None
        data["recording"] = recording
        data["delete_buffered_audio"] = not recording
    if marketing is not None:
        try:
            await CustomerRepo(session).merge_profile(
                customer_id,
                {"consent_marketing": marketing},
                "stated",
                call_id,
            )
        except LookupError:
            return _fail("unknown_customer", "No customer exists for this call.")
        data["marketing"] = marketing
    await session.flush()
    return {"ok": True, "data": data}


async def end_call(
    session: AsyncSession,
    *,
    call_id: str,
    reason: str,
) -> dict[str, Any]:
    """Mark the call ended. The live pipeline still has to stop the audio."""
    try:
        EndReason(reason)
    except ValueError:
        return _fail("invalid_reason", "reason must be a known end reason.")
    call = await _call_row(session, call_id)
    if call is None:
        return _fail("unknown_call", "No call exists for this save.")
    outcome = call.outcome
    stage = call.stage_reached
    finished = await CallRepo(session).finish(call_id, reason, outcome, stage)
    return {
        "ok": True,
        "data": {"end_reason": finished.end_reason.value if finished.end_reason else reason},
    }


def _lead_refusal(profile: CustomerProfile) -> dict[str, Any] | None:
    if profile.open_case is not None:
        return _fail(
            "service_call",
            "This customer has an open service request or complaint. Do not open a lead.",
        )
    offer = profile.offer
    if offer is not None and offer.kind.value == "fd_path":
        return _fail(
            "fd_path",
            "This is a fixed-deposit path. Book a callback. Do not open an application.",
        )
    return None


def _fallback_callback_time(now: datetime, timezone: str) -> datetime:
    """Tomorrow 11:00 in the caller's zone, as UTC."""
    try:
        zone = ZoneInfo(timezone)
    except Exception:
        zone = ZoneInfo("Asia/Kolkata")
    tomorrow = (now.astimezone(zone) + timedelta(days=1)).replace(
        hour=11, minute=0, second=0, microsecond=0
    )
    return tomorrow.astimezone(UTC)


def _secret_text(text: str) -> bool:
    if _PAN.search(text) or _AADHAAR.search(text) or _CVV.search(text) or _OTP.search(text):
        return True
    for match in _CARD.finditer(text):
        digits = re.sub(r"\D", "", match.group(0))
        if 13 <= len(digits) <= 19 and _luhn(digits):
            return True
    return False


def _luhn(digits: str) -> bool:
    total = 0
    for index, char in enumerate(reversed(digits)):
        value = int(char)
        if index % 2 == 1:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return total % 10 == 0


async def _require_call(session: AsyncSession, call_id: str) -> dict[str, Any] | None:
    if await _call_row(session, call_id) is None:
        return _fail("unknown_call", "No call exists for this save.")
    return None


async def _call_row(session: AsyncSession, call_id: str) -> CallRow | None:
    return await session.get(CallRow, call_id)


def _fail(code: str, message: str) -> dict[str, Any]:
    return {"ok": False, "error": {"code": code, "message_for_agent": message}}
