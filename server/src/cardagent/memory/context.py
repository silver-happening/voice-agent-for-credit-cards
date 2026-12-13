"""Load a caller's memory and render it for the agent prompt.

``load_customer_context`` reads the customer for a mobile number, the latest
fact per key, the three newest summaries, open leads, and open callbacks in
one statement.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.contracts.callback_schema import Callback
from cardagent.contracts.customer_fact_schema import CustomerFact
from cardagent.contracts.customer_profile_schema import CustomerProfile
from cardagent.contracts.lead_schema import Lead
from cardagent.memory.phone import indian_mobile_e164
from cardagent.memory.repos import Customer

_PROMPT_TOKEN_LIMIT = 250
_OPEN_LEAD_STATUSES = ("new", "contacted")

_CONTEXT_SQL = text(
    """
    SELECT
        c.id,
        c.visitor_id,
        c.persona_id,
        c.display_name,
        c.phone_e164,
        c.email,
        c.profile,
        c.created_at,
        c.updated_at,
        facts.facts,
        summaries.summaries,
        open_leads.open_leads,
        open_callbacks.open_callbacks
    FROM customers AS c
    LEFT JOIN LATERAL (
        SELECT COALESCE(
            jsonb_agg(
                jsonb_build_object(
                    'key', f.key,
                    'value', f.value,
                    'source', f.source,
                    'confidence', f.confidence,
                    'call_id', f.call_id,
                    'created_at', f.created_at
                )
                ORDER BY f.key
            ),
            '[]'::jsonb
        ) AS facts
        FROM (
            SELECT DISTINCT ON (key)
                key, value, source, confidence, call_id, created_at
            FROM customer_facts
            WHERE customer_id = c.id
            ORDER BY key, created_at DESC, id DESC
        ) AS f
    ) AS facts ON true
    LEFT JOIN LATERAL (
        SELECT COALESCE(
            jsonb_agg(
                jsonb_build_object(
                    'call_id', s.call_id,
                    'customer_id', s.customer_id,
                    'summary', s.summary,
                    'facts_extracted', s.facts_extracted,
                    'next_step', s.next_step,
                    'started_at', s.started_at
                )
                ORDER BY s.started_at DESC
            ),
            '[]'::jsonb
        ) AS summaries
        FROM (
            SELECT
                cs.call_id,
                cs.customer_id,
                cs.summary,
                cs.facts_extracted,
                cs.next_step,
                ca.started_at
            FROM call_summaries AS cs
            JOIN calls AS ca ON ca.call_id = cs.call_id
            WHERE cs.customer_id = c.id
            ORDER BY ca.started_at DESC
            LIMIT 3
        ) AS s
    ) AS summaries ON true
    LEFT JOIN LATERAL (
        SELECT COALESCE(
            jsonb_agg(
                jsonb_build_object(
                    'lead_id', l.lead_id,
                    'customer_id', l.customer_id,
                    'call_id', l.call_id,
                    'card_id', l.card_id,
                    'full_name', l.full_name,
                    'phone_e164', l.phone_e164,
                    'email', l.email,
                    'city', l.city,
                    'consent_contact', l.consent_contact,
                    'consent_terms_disclosed', l.consent_terms_disclosed,
                    'intent', l.intent,
                    'status', l.status,
                    'created_at', l.created_at
                )
            ),
            '[]'::jsonb
        ) AS open_leads
        FROM leads AS l
        WHERE l.customer_id = c.id
          AND l.status IN ('new', 'contacted')
    ) AS open_leads ON true
    LEFT JOIN LATERAL (
        SELECT COALESCE(
            jsonb_agg(
                jsonb_build_object(
                    'callback_id', cb.callback_id,
                    'customer_id', cb.customer_id,
                    'call_id', cb.call_id,
                    'phone_e164', cb.phone_e164,
                    'scheduled_for', cb.scheduled_for,
                    'timezone', cb.timezone,
                    'topic', cb.topic,
                    'status', cb.status,
                    'created_at', cb.created_at
                )
            ),
            '[]'::jsonb
        ) AS open_callbacks
        FROM callbacks AS cb
        WHERE cb.customer_id = c.id
          AND cb.status = 'scheduled'
    ) AS open_callbacks ON true
    WHERE c.phone_e164 = :phone
    """
)


@dataclass(frozen=True)
class StoredSummary:
    call_id: str
    customer_id: str
    summary: str
    facts_extracted: list[dict[str, Any]]
    next_step: str | None
    started_at: datetime


@dataclass
class CustomerContext:
    customer: Customer | None
    profile: CustomerProfile | None
    facts: list[CustomerFact]
    last_summaries: list[StoredSummary]
    open_leads: list[Lead]
    open_callbacks: list[Callback]


def empty_context() -> CustomerContext:
    return CustomerContext(
        customer=None,
        profile=None,
        facts=[],
        last_summaries=[],
        open_leads=[],
        open_callbacks=[],
    )


async def load_customer_context(
    session: AsyncSession,
    phone: str,
    persona_id: str | None = None,
) -> CustomerContext:
    """Load memory for this mobile number.

    ``persona_id`` is accepted so a caller can pass the same arguments as
    ``get_or_create_by_phone``. The phone number is unique, so this read does
    not filter on the persona and does not write it.
    """
    _ = persona_id
    normalized = indian_mobile_e164(phone)
    if normalized is None:
        return empty_context()
    result = await session.execute(_CONTEXT_SQL, {"phone": normalized})
    row = result.mappings().one_or_none()
    if row is None:
        return empty_context()
    profile = CustomerProfile.model_validate(_as_object(row["profile"]))
    customer = Customer(
        id=str(row["id"]),
        visitor_id=row["visitor_id"],
        persona_id=row["persona_id"],
        display_name=row["display_name"],
        phone_e164=row["phone_e164"],
        email=row["email"],
        profile=profile,
        created_at=_parse_dt(row["created_at"]),
        updated_at=_parse_dt(row["updated_at"]),
    )
    facts = [CustomerFact.model_validate(item) for item in _as_list(row["facts"])]
    summaries = [_summary(item) for item in _as_list(row["summaries"])]
    summaries.sort(key=lambda item: item.started_at, reverse=True)
    leads = [Lead.model_validate(item) for item in _as_list(row["open_leads"])]
    callbacks = [Callback.model_validate(item) for item in _as_list(row["open_callbacks"])]
    return CustomerContext(
        customer=customer,
        profile=profile,
        facts=facts,
        last_summaries=summaries[:3],
        open_leads=leads,
        open_callbacks=callbacks,
    )


def to_prompt(ctx: CustomerContext) -> str:
    """Render memory in at most 250 tokens.

    The shape is "What we know about this customer: …; Last call (date): …;
    Pending: callback on …". Missing pieces are left out, except the opening
    clause.
    """
    if ctx.customer is None or ctx.profile is None:
        return "What we know about this customer: nothing yet."
    known = _known_parts(ctx)
    known_text = ", ".join(known) if known else "nothing stored yet"
    line = f"What we know about this customer: {known_text}"
    if ctx.last_summaries:
        last = max(ctx.last_summaries, key=lambda item: item.started_at)
        summary = " ".join(last.summary.split())
        stamp = last.started_at.astimezone(UTC).date().isoformat()
        line += f"; Last call ({stamp}): {summary}"
    pending = _pending(ctx)
    if pending:
        line += f"; Pending: {pending}"
    return _fit(line, _PROMPT_TOKEN_LIMIT)


def _known_parts(ctx: CustomerContext) -> list[str]:
    profile = ctx.profile
    parts: list[str] = []
    if profile is None:
        return parts
    if profile.display_name:
        parts.append(profile.display_name)
    if profile.employment_type is not None:
        parts.append(profile.employment_type.value.replace("_", " "))
    if profile.income_band_annual is not None:
        parts.append(f"income {profile.income_band_annual.value}")
    if profile.goals:
        parts.append("goals " + ", ".join(goal.root for goal in profile.goals))
    if profile.existing_cards:
        parts.append("existing cards " + ", ".join(card.root for card in profile.existing_cards))
    if profile.holds_hdfc_card:
        parts.append("holds an HDFC card")
    elif profile.source.value != "empty":
        parts.append("no HDFC card on record")
    skip = {"display_name", "employment_type", "income_band_annual", "goals"}
    for fact in sorted(ctx.facts, key=lambda item: item.key):
        if fact.key in skip:
            continue
        parts.append(f"{fact.key.replace('_', ' ')} {_fact_text(fact.value)}")
    return parts


def _fact_text(value: object) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    return str(value)


def _pending(ctx: CustomerContext) -> str:
    if ctx.open_callbacks:
        soonest = min(ctx.open_callbacks, key=lambda item: item.scheduled_for)
        when = soonest.scheduled_for.astimezone(UTC).strftime("%Y-%m-%d %H:%M UTC")
        return f"callback on {when}"
    if ctx.open_leads:
        card_id = sorted(lead.card_id for lead in ctx.open_leads)[0]
        return f"lead for {card_id}"
    return ""


def _estimate_tokens(text_value: str) -> int:
    """Conservative stand-in for a BPE count. ASCII uses one token per 3 characters."""
    if text_value.isascii():
        return max(1, (len(text_value) + 2) // 3)
    return max(1, len(text_value))


def _fit(text_value: str, limit: int) -> str:
    if _estimate_tokens(text_value) <= limit:
        return text_value
    trimmed = text_value
    suffix = "..."
    while trimmed and _estimate_tokens(trimmed + suffix) > limit:
        trimmed = trimmed[:-1]
    return trimmed.rstrip() + suffix


def _summary(value: object) -> StoredSummary:
    item = _as_object(value)
    next_step = item.get("next_step")
    facts = item.get("facts_extracted")
    return StoredSummary(
        call_id=str(item["call_id"]),
        customer_id=str(item["customer_id"]),
        summary=str(item["summary"]),
        facts_extracted=_fact_dicts(facts),
        next_step=str(next_step) if isinstance(next_step, str) else None,
        started_at=_parse_dt(item["started_at"]),
    )


def _fact_dicts(value: object) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in _as_list(value):
        obj = _as_object(item)
        rows.append(obj)
    return rows


def _as_list(value: object) -> Sequence[object]:
    if value is None:
        return []
    if isinstance(value, str):
        loaded = json.loads(value)
        if not isinstance(loaded, list):
            raise TypeError("expected a JSON list")
        return loaded
    if isinstance(value, list):
        return value
    raise TypeError("expected a list")


def _as_object(value: object) -> dict[str, Any]:
    if isinstance(value, str):
        loaded = json.loads(value)
        if not isinstance(loaded, dict):
            raise TypeError("expected a JSON object")
        return loaded
    if isinstance(value, dict):
        return value
    raise TypeError("expected an object")


def _parse_dt(value: object) -> datetime:
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value
    if isinstance(value, str):
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=UTC)
        return parsed
    raise TypeError("expected a timestamp")


# Re-exported so callers can see which lead statuses count as open.
OPEN_LEAD_STATUSES = _OPEN_LEAD_STATUSES
