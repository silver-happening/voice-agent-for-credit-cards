"""Public reads of the requests passed on to a person.

Read only. The queue page lists them by queue. A missing database returns an
empty list and does not raise.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

import structlog
from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.api.analytics import FactoryGetter
from cardagent.memory.models import CustomerRow, HandoffRow
from cardagent.tools.handoff import KINDS, QUEUES

logger = structlog.get_logger(__name__)
_LIMIT = 200


def build_handoffs_router(factory_getter: FactoryGetter) -> APIRouter:
    router = APIRouter()

    @router.get("/api/handoffs")
    async def handoffs(queue: str | None = None) -> dict[str, Any]:
        try:
            factory = await factory_getter()
            if factory is None:
                return {"available": False, "queues": list(QUEUES), "handoffs": []}
            async with factory() as session:
                rows = await read_handoffs(session, queue=queue)
        except Exception:
            logger.warning("handoffs could not be read")
            return {"available": False, "queues": list(QUEUES), "handoffs": []}
        return {"available": True, "queues": list(QUEUES), "handoffs": rows}

    return router


async def read_handoffs(
    session: AsyncSession,
    *,
    queue: str | None = None,
    call_id: str | None = None,
) -> list[dict[str, Any]]:
    stmt = (
        select(HandoffRow, CustomerRow.display_name)
        .outerjoin(CustomerRow, CustomerRow.id == HandoffRow.customer_id)
        .order_by(HandoffRow.created_at.desc())
        .limit(_LIMIT)
    )
    if queue in QUEUES:
        stmt = stmt.where(HandoffRow.queue == queue)
    if call_id is not None:
        stmt = stmt.where(HandoffRow.call_id == call_id)
    result = await session.execute(stmt)
    return [_view(row, name) for row, name in result.all()]


def _view(row: HandoffRow, name: str | None) -> dict[str, Any]:
    spec = KINDS.get(row.kind)
    return {
        "id": row.id,
        "call_id": row.call_id,
        "kind": row.kind,
        "label": spec.label if spec else row.kind,
        "queue": row.queue,
        "card_id": row.card_id,
        "summary": row.summary,
        "caller_question": row.caller_question,
        "documents": list(row.documents),
        "customer_name": name,
        "phone_e164": row.phone_e164,
        "email": row.email,
        "consent_contact": row.consent_contact,
        "preferred_time_text": row.preferred_time_text,
        "status": row.status,
        "created_at": _iso(row.created_at),
    }


def _iso(value: datetime) -> str:
    return value.isoformat()
