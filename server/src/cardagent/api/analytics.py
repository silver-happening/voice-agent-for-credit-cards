"""Public reads of finished calls for the analytics page.

The page shows reply time, whether the figures matched the card, and whether
the rules held. Quality grades stay empty until a judge scores the call.
A missing database returns an empty list and does not raise.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from datetime import datetime
from typing import Any

import structlog
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from cardagent.memory.models import CallEvalRow, CallRow, CustomerRow, TurnRow
from cardagent.transport.ids import is_uuid7

logger = structlog.get_logger(__name__)

FactoryGetter = Callable[[], Awaitable[async_sessionmaker[AsyncSession] | None]]

_LIST_LIMIT = 100
_NO_TIME = "Reply time was not recorded"


def build_analytics_router(factory_getter: FactoryGetter) -> APIRouter:
    """``GET /api/analytics/calls`` and one call under that path."""
    router = APIRouter()

    @router.get("/api/analytics/calls")
    async def list_calls() -> dict[str, Any]:
        factory = await _factory(factory_getter)
        if factory is None:
            return {"available": False, "calls": []}
        try:
            async with factory() as session:
                calls = await read_finished_calls(session)
        except Exception:
            _warn()
            return {"available": False, "calls": []}
        return {"available": True, "calls": calls}

    @router.get("/api/analytics/calls/{call_id}")
    async def one_call(call_id: str) -> dict[str, Any]:
        if not is_uuid7(call_id):
            raise HTTPException(status_code=404)
        factory = await _factory(factory_getter)
        if factory is None:
            return {"available": False, "call": None}
        try:
            async with factory() as session:
                detail = await read_call(session, call_id)
        except Exception:
            _warn()
            return {"available": False, "call": None}
        if detail is None:
            raise HTTPException(status_code=404)
        return {"available": True, **detail}

    return router


async def read_finished_calls(session: AsyncSession) -> list[dict[str, Any]]:
    """Finished calls, newest first, with the three checks."""
    stmt = (
        select(
            CallRow,
            CustomerRow.phone_e164,
            CustomerRow.display_name,
            CallEvalRow.document,
        )
        .outerjoin(CustomerRow, CustomerRow.id == CallRow.customer_id)
        .outerjoin(CallEvalRow, CallEvalRow.call_id == CallRow.call_id)
        .where(CallRow.ended_at.is_not(None))
        .order_by(CallRow.started_at.desc())
        .limit(_LIST_LIMIT)
    )
    rows = (await session.execute(stmt)).all()
    return [_summary(call, phone, name, document) for call, phone, name, document in rows]


async def read_call(session: AsyncSession, call_id: str) -> dict[str, Any] | None:
    """One finished or open call, its spoken lines, and its score."""
    stmt = (
        select(
            CallRow,
            CustomerRow.phone_e164,
            CustomerRow.display_name,
            CallEvalRow.document,
        )
        .outerjoin(CustomerRow, CustomerRow.id == CallRow.customer_id)
        .outerjoin(CallEvalRow, CallEvalRow.call_id == CallRow.call_id)
        .where(CallRow.call_id == call_id)
    )
    row = (await session.execute(stmt)).one_or_none()
    if row is None:
        return None
    call, phone, name, document = row
    turns = await session.scalars(
        select(TurnRow).where(TurnRow.call_id == call_id).order_by(TurnRow.turn_index)
    )
    from cardagent.api.handoffs import read_handoffs

    return {
        "call": _summary(call, phone, name, document),
        "turns": [_turn(turn) for turn in turns],
        "score": _score(document),
        "handoffs": await read_handoffs(session, call_id=call_id),
    }


def _summary(
    call: CallRow,
    phone: str | None,
    name: str | None,
    document: dict[str, Any] | None,
) -> dict[str, Any]:
    reply = _reply(document)
    figures = _figures(document)
    rules = _rules(document)
    return {
        "call_id": call.call_id,
        "started_at": _iso(call.started_at),
        "ended_at": _iso(call.ended_at),
        "phone_e164": phone,
        "display_name": name,
        "outcome": call.outcome,
        "stage_reached": call.stage_reached,
        "reply": reply,
        "figures": figures,
        "rules_held": rules["held"],
    }


def _score(document: dict[str, Any] | None) -> dict[str, Any] | None:
    if not isinstance(document, dict):
        return None
    raw_scores = document.get("scores")
    scores: dict[str, Any] = raw_scores if isinstance(raw_scores, dict) else {}
    note = document.get("judge_rationale")
    return {
        "reply": _reply(document),
        "figures": _figures(document),
        "rules": _rules(document),
        "quality": {
            "recommendation_fit": _grade(scores.get("recommendation_fit")),
            "clarity_brevity": _grade(scores.get("clarity_brevity")),
            "tone_empathy": _grade(scores.get("tone_empathy")),
            "goal_progress": _grade(scores.get("goal_progress")),
            "language_match": _grade(scores.get("language_match")),
        },
        "note": note if isinstance(note, str) else "",
    }


def _reply(document: dict[str, Any] | None) -> dict[str, Any]:
    empty = {
        "recorded": False,
        "p50_ms": None,
        "p95_ms": None,
        "llm_ttft_p50_ms": None,
        "stt_p50_ms": None,
        "tts_ttfb_p50_ms": None,
    }
    if not isinstance(document, dict):
        return empty
    rationale = document.get("judge_rationale")
    if isinstance(rationale, str) and rationale.startswith(_NO_TIME):
        return empty
    latency = document.get("latency")
    if not isinstance(latency, dict):
        return empty
    return {
        "recorded": True,
        "p50_ms": _ms(latency.get("v2v_p50")),
        "p95_ms": _ms(latency.get("v2v_p95")),
        "llm_ttft_p50_ms": _ms(latency.get("llm_ttft_p50")),
        "stt_p50_ms": _ms(latency.get("stt_p50")),
        "tts_ttfb_p50_ms": _ms(latency.get("tts_ttfb_p50")),
    }


def _figures(document: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(document, dict):
        return {"checked": False, "total": 0, "correct": 0, "mismatches": []}
    facts = document.get("fact_accuracy")
    if not isinstance(facts, dict):
        return {"checked": False, "total": 0, "correct": 0, "mismatches": []}
    total = facts.get("claims_total")
    correct = facts.get("claims_correct")
    count = total if isinstance(total, int) else 0
    right = correct if isinstance(correct, int) else 0
    mismatches = facts.get("mismatches")
    lines = []
    if isinstance(mismatches, list):
        for item in mismatches:
            if not isinstance(item, dict):
                continue
            claim = item.get("claim")
            expected = item.get("expected")
            if isinstance(claim, str) and isinstance(expected, str):
                lines.append({"claim": claim, "expected": expected})
    return {
        "checked": count > 0,
        "total": count,
        "correct": right,
        "mismatches": lines,
    }


def _rules(document: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(document, dict):
        return {"held": None, "violations": []}
    compliance = document.get("compliance")
    if not isinstance(compliance, dict) or not isinstance(compliance.get("passed"), bool):
        return {"held": None, "violations": []}
    raw = compliance.get("violations")
    violations = []
    if isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                continue
            rule_id = item.get("rule_id")
            detail = item.get("detail")
            if isinstance(rule_id, str) and isinstance(detail, str):
                violations.append(
                    {
                        "rule_id": rule_id,
                        "turn_index": item.get("turn_index")
                        if isinstance(item.get("turn_index"), int)
                        else None,
                        "detail": detail,
                    }
                )
    return {"held": compliance["passed"], "violations": violations}


def _turn(turn: TurnRow) -> dict[str, Any]:
    said = turn.text
    if turn.role == "assistant" and turn.spoken_text:
        said = turn.spoken_text
    return {
        "index": turn.turn_index,
        "role": turn.role,
        "text": said,
        "interrupted": turn.interrupted,
    }


def _grade(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    if 1 <= value <= 5:
        return value
    return None


def _ms(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def _iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    return value.isoformat()


_WARNED = False


def _warn() -> None:
    global _WARNED
    if _WARNED:
        return
    _WARNED = True
    logger.warning("analytics could not read the call notes")


async def _factory(
    factory_getter: FactoryGetter,
) -> async_sessionmaker[AsyncSession] | None:
    try:
        return await factory_getter()
    except Exception:
        _warn()
        return None
