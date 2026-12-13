"""Test callers stored in Postgres, and loading one for a call.

A persona is a seed row (``data/seed/customers.json``). The table is filled
from that file the first time it is read empty. Starting a call as a persona
resets that caller's record to the seed, so every test call begins the same.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.knowledge.seed import session_profile, validate_seed
from cardagent.memory.context import CustomerContext, StoredSummary
from cardagent.memory.models import CustomerFactRow, CustomerRow, PersonaRow
from cardagent.memory.repos import Customer, CustomerRepo

PUBLIC_KEYS = ("persona_id", "display_name", "source", "blurb", "holds_hdfc_card")


def public_view(data: dict[str, Any]) -> dict[str, Any]:
    """What the call page may show. Email and tester notes stay here."""
    view = {key: data.get(key) for key in PUBLIC_KEYS}
    view["phone_e164"] = persona_phone(data)
    view["offer"] = data.get("offer")
    view["open_case"] = data.get("open_case")
    profile = data.get("profile")
    view["dnd_banking"] = bool(profile.get("dnd_banking")) if isinstance(profile, dict) else False
    return view


async def upsert_personas(session: AsyncSession, rows: list[dict[str, Any]]) -> int:
    for order, row in enumerate(rows):
        existing = await session.get(PersonaRow, str(row["persona_id"]))
        if existing is None:
            session.add(PersonaRow(persona_id=str(row["persona_id"]), sort_order=order, data=row))
        else:
            existing.sort_order = order
            existing.data = row
            existing.updated_at = datetime.now(UTC)
    await session.flush()
    return len(rows)


async def ensure_seeded(session: AsyncSession) -> None:
    """Fill an empty table from the seed file."""
    count = await session.scalar(select(func.count()).select_from(PersonaRow))
    if count:
        return
    await upsert_personas(session, validate_seed())
    await session.commit()


async def list_personas(session: AsyncSession) -> list[dict[str, Any]]:
    await ensure_seeded(session)
    rows = await session.scalars(select(PersonaRow).order_by(PersonaRow.sort_order))
    return [dict(row.data) for row in rows]


async def get_persona(session: AsyncSession, persona_id: str) -> dict[str, Any] | None:
    await ensure_seeded(session)
    row = await session.get(PersonaRow, persona_id)
    return dict(row.data) if row is not None else None


def persona_phone(data: dict[str, Any]) -> str | None:
    profile = data.get("profile")
    phone = profile.get("phone_e164") if isinstance(profile, dict) else None
    return phone if isinstance(phone, str) and phone else None


async def apply_persona(
    session: AsyncSession,
    data: dict[str, Any],
    visitor_id: str,
) -> Customer | None:
    """Make the caller's stored record match the seed row. Facts are cleared."""
    phone = persona_phone(data)
    if phone is None:
        return None
    persona_id = str(data["persona_id"])
    customer = await CustomerRepo(session).get_or_create_by_phone(phone, visitor_id, persona_id)
    profile = session_profile(data).model_copy(update={"customer_id": customer.id})
    row = await session.get(CustomerRow, customer.id)
    if row is None:
        return None
    row.persona_id = persona_id
    row.display_name = data.get("display_name")
    row.email = profile.email
    row.profile = profile.model_dump(mode="json")
    row.updated_at = datetime.now(UTC)
    await session.execute(delete(CustomerFactRow).where(CustomerFactRow.customer_id == customer.id))
    await session.flush()
    return await CustomerRepo(session).get(customer.id) or customer


def persona_context(ctx: CustomerContext, data: dict[str, Any]) -> CustomerContext:
    """Use the seed's earlier calls. Leads and callbacks from test calls are left out."""
    summaries: list[StoredSummary] = []
    customer_id = ctx.customer.id if ctx.customer is not None else ""
    for item in data.get("prior_summaries") or []:
        stamp = datetime.fromisoformat(str(item["date"])).replace(hour=12, tzinfo=UTC)
        summaries.append(
            StoredSummary(
                call_id="",
                customer_id=customer_id,
                summary=str(item["summary"]),
                facts_extracted=[],
                next_step=str(item.get("next_step") or "") or None,
                started_at=stamp,
            )
        )
    summaries.sort(key=lambda entry: entry.started_at, reverse=True)
    return replace(ctx, last_summaries=summaries[:3], open_leads=[], open_callbacks=[])
