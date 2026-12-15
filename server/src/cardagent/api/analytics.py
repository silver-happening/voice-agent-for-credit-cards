"""Public reads of finished calls for the analytics page.

The page shows reply time, whether the figures matched the card, and whether
the rules held. Quality grades are filled in by the judge after the call ends.
A missing database returns an empty list and does not raise.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from datetime import datetime
from typing import Any

import structlog
from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from cardagent.api.metrics import CallFacts, build_summary, load_pricing, overall_grade
from cardagent.evals.judge import SCORE_NAMES
from cardagent.evals.outcome import final_outcome
from cardagent.memory.models import (
    CallbackRow,
    CallEvalRow,
    CallEventRow,
    CallRow,
    CustomerFactRow,
    CustomerRow,
    LeadRow,
    TurnRow,
)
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

    @router.get("/api/analytics/summary")
    async def summary() -> dict[str, Any]:
        factory = await _factory(factory_getter)
        if factory is None:
            return {"available": False}
        try:
            async with factory() as session:
                facts = await read_call_facts(session)
            return {"available": True, **build_summary(facts, load_pricing())}
        except Exception:
            _warn()
            return {"available": False}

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
    tools = await _tool_counts(session, [call.call_id for call, *_ in rows])
    out = []
    for call, phone, name, document in rows:
        item = _summary(call, phone, name, document)
        item["tools"] = tools.get(call.call_id, {})
        out.append(item)
    return out


_SUMMARY_LIMIT = 500


async def read_call_facts(session: AsyncSession) -> list[CallFacts]:
    """The most recent finished calls, reduced to what the totals need."""
    calls = list(
        await session.scalars(
            select(CallRow)
            .where(CallRow.ended_at.is_not(None))
            .order_by(CallRow.started_at.desc())
            .limit(_SUMMARY_LIMIT)
        )
    )
    ids = [call.call_id for call in calls]
    turns: dict[str, list[dict[str, Any]]] = {}
    last_caller: dict[str, str] = {}
    grades: dict[str, dict[str, int | None]] = {}
    if ids:
        for call_id, document in (
            await session.execute(
                select(CallEvalRow.call_id, CallEvalRow.document).where(
                    CallEvalRow.call_id.in_(ids)
                )
            )
        ).all():
            scores = document.get("scores") if isinstance(document, dict) else None
            if isinstance(scores, dict):
                grades[call_id] = {key: _grade(scores.get(key)) for key in SCORE_NAMES}
        for call_id, metrics in (
            await session.execute(
                select(TurnRow.call_id, TurnRow.metrics).where(
                    TurnRow.call_id.in_(ids), TurnRow.metrics.is_not(None)
                )
            )
        ).all():
            if isinstance(metrics, dict):
                turns.setdefault(call_id, []).append(metrics)
        said = (
            await session.execute(
                select(CallEventRow.call_id, CallEventRow.payload)
                .where(CallEventRow.event_type == "utterance", CallEventRow.call_id.in_(ids))
                .order_by(CallEventRow.ts)
            )
        ).all()
        for call_id, payload in said:
            if isinstance(payload, dict) and payload.get("role") == "user":
                last_caller[call_id] = str(payload.get("text") or "")
    facts = []
    for call in calls:
        if call.ended_at is None:
            continue
        facts.append(
            CallFacts(
                outcome=call.outcome,
                end_reason=call.end_reason,
                duration_s=max(0.0, (call.ended_at - call.started_at).total_seconds()),
                last_caller_line=last_caller.get(call.call_id, ""),
                turns=turns.get(call.call_id, []),
                grades=grades.get(call.call_id),
            )
        )
    return facts


async def _tool_counts(session: AsyncSession, call_ids: list[str]) -> dict[str, dict[str, int]]:
    """How many times each tool ran, per call."""
    if not call_ids:
        return {}
    name = CallEventRow.payload["name"].astext
    stmt = (
        select(CallEventRow.call_id, name, func.count())
        .where(CallEventRow.event_type == "tool.called", CallEventRow.call_id.in_(call_ids))
        .group_by(CallEventRow.call_id, name)
    )
    counts: dict[str, dict[str, int]] = {}
    for call_id, tool, count in (await session.execute(stmt)).all():
        if isinstance(tool, str):
            counts.setdefault(call_id, {})[tool] = int(count)
    return counts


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
    turns_list = list(
        await session.scalars(
            select(TurnRow).where(TurnRow.call_id == call_id).order_by(TurnRow.turn_index)
        )
    )
    events = list(
        await session.scalars(
            select(CallEventRow).where(CallEventRow.call_id == call_id).order_by(CallEventRow.ts)
        )
    )
    journey = build_journey(call.started_at, turns_list, events)
    from cardagent.api.handoffs import read_handoffs

    return {
        "call": _summary(call, phone, name, document),
        "customer": await read_customer(session, call.customer_id),
        "turns": [_turn(turn) for turn in turns_list],
        "journey": journey,
        "score": _score(document),
        "handoffs": await read_handoffs(session, call_id=call_id),
    }


_PROFILE_FIELDS = (
    "age_band",
    "employment_type",
    "income_band_annual",
    "credit_score_band",
    "monthly_spend_band",
    "spend_categories",
    "existing_cards",
    "goals",
    "preferred_language",
    "holds_hdfc_card",
    "consent_marketing",
    "dnd_banking",
    "source",
)


async def read_customer(session: AsyncSession, customer_id: str | None) -> dict[str, Any] | None:
    """What is stored about the caller: profile, noted facts, leads, callbacks."""
    if not customer_id:
        return None
    row = await session.get(CustomerRow, customer_id)
    if row is None:
        return None
    profile = row.profile if isinstance(row.profile, dict) else {}
    facts = (
        await session.scalars(
            select(CustomerFactRow)
            .where(CustomerFactRow.customer_id == customer_id)
            .order_by(CustomerFactRow.created_at.desc())
            .limit(40)
        )
    ).all()
    leads = (
        await session.scalars(
            select(LeadRow)
            .where(LeadRow.customer_id == customer_id)
            .order_by(LeadRow.created_at.desc())
            .limit(10)
        )
    ).all()
    callbacks = (
        await session.scalars(
            select(CallbackRow)
            .where(CallbackRow.customer_id == customer_id)
            .order_by(CallbackRow.created_at.desc())
            .limit(10)
        )
    ).all()
    total = await session.scalar(
        select(func.count()).select_from(CallRow).where(CallRow.customer_id == customer_id)
    )
    offer = profile.get("offer")
    open_case = profile.get("open_case")
    return {
        "id": row.id,
        "name": row.display_name,
        "phone_e164": row.phone_e164,
        "email": row.email,
        "persona_id": row.persona_id,
        "since": _iso(row.created_at),
        "calls": int(total or 0),
        "profile": {key: profile.get(key) for key in _PROFILE_FIELDS},
        "offer": offer if isinstance(offer, dict) else None,
        "open_case": open_case if isinstance(open_case, dict) else None,
        "facts": [
            {
                "key": fact.key,
                "value": fact.value,
                "source": fact.source,
                "confidence": fact.confidence,
            }
            for fact in facts
        ],
        "leads": [
            {
                "card_id": lead.card_id,
                "status": lead.status,
                "intent": lead.intent,
                "city": lead.city,
                "created_at": _iso(lead.created_at),
            }
            for lead in leads
        ],
        "callbacks": [
            {
                "scheduled_for": _iso(cb.scheduled_for),
                "topic": cb.topic,
                "status": cb.status,
            }
            for cb in callbacks
        ],
    }


_SKIPPED_EVENTS = frozenset({"turn.metrics", "turn.interrupted", "bot.tts_started", "tool.result"})


def build_journey(
    started: datetime,
    turns: list[TurnRow],
    events: list[CallEventRow],
) -> list[dict[str, Any]]:
    """Everything that happened on the call in order: speech, stages, tools, lookups, rules."""
    items: list[dict[str, Any]] = []

    def at(moment: datetime) -> int:
        return max(0, int((moment - started).total_seconds() * 1000))

    for turn in turns:
        metrics = turn.metrics if isinstance(turn.metrics, dict) else {}
        if (
            _ms(metrics.get("voice_to_voice_ms")) is None
            and _ms(metrics.get("llm_ttft_ms")) is None
        ):
            continue
        items.append(
            {
                "kind": "timing",
                "at_ms": at(turn.started_at),
                "reply_ms": _ms(metrics.get("voice_to_voice_ms")),
                "llm_ms": _ms(metrics.get("llm_ttft_ms")),
                "voice_ms": _ms(metrics.get("tts_ttfb_ms")),
                "input_tokens": metrics.get("llm_input_tokens"),
            }
        )

    results = [e for e in events if e.event_type == "tool.result"]
    for event in events:
        payload = event.payload if isinstance(event.payload, dict) else {}
        kind = event.event_type
        if kind in _SKIPPED_EVENTS:
            continue
        item: dict[str, Any] = {"at_ms": at(event.ts)}
        if kind == "utterance":
            item.update(
                kind="said",
                role=payload.get("role"),
                text=payload.get("text") or "",
                interrupted=bool(payload.get("interrupted")),
            )
        elif kind == "stage.changed":
            item.update(
                kind="stage",
                stage=payload.get("stage"),
                previous=payload.get("previous"),
                card_id=payload.get("card_id"),
                by=payload.get("by") or "model",
            )
        elif kind == "tool.called":
            result = next(
                (
                    r
                    for r in results
                    if r.payload.get("name") == payload.get("name") and r.ts >= event.ts
                ),
                None,
            )
            if result is not None:
                results.remove(result)
            data = result.payload if result is not None else {}
            error = data.get("error")
            item.update(
                kind="tool",
                name=payload.get("name"),
                arguments=payload.get("arguments") or {},
                ok=data.get("ok") if result is not None else None,
                error=error.get("code") if isinstance(error, dict) else None,
                result=data.get("data") if isinstance(data.get("data"), dict) else None,
            )
        elif kind == "retrieval.done":
            item.update(
                kind="lookup",
                chunk_ids=payload.get("chunk_ids") or [],
                latency_ms=_ms(payload.get("latency_ms")),
            )
        elif kind == "guardrail.triggered":
            item.update(
                kind="rule",
                rule_id=payload.get("rule_id"),
                severity=payload.get("severity"),
                action=payload.get("action"),
                detail=payload.get("detail") or "",
            )
        elif kind == "handoff.created":
            item.update(kind="handoff", **{k: v for k, v in payload.items() if k != "kind"})
            item["handoff_kind"] = payload.get("kind")
        elif kind == "greeting.queued":
            item.update(kind="voice", label="Greeting queued", trigger=payload.get("trigger"))
        elif kind == "bot.first_audio":
            item.update(kind="voice", label="First audio played")
        elif kind == "voice.error":
            item.update(kind="voice", label="Voice error", detail=payload.get("message"))
        else:
            continue
        items.append(item)
    items.sort(key=lambda entry: entry["at_ms"])
    return items


def _summary(
    call: CallRow,
    phone: str | None,
    name: str | None,
    document: dict[str, Any] | None,
) -> dict[str, Any]:
    reply = _reply(document)
    figures = _figures(document)
    rules = _rules(document)
    outcome = call.outcome
    if call.ended_at is not None:
        # Calls stored before the ending was recorded have no outcome. Work it out.
        outcome = final_outcome(outcome, call.end_reason)
    duration = None
    if call.ended_at is not None:
        duration = max(0.0, (call.ended_at - call.started_at).total_seconds())
    return {
        "call_id": call.call_id,
        "started_at": _iso(call.started_at),
        "ended_at": _iso(call.ended_at),
        "duration_s": duration,
        "phone_e164": phone,
        "display_name": name,
        "outcome": outcome,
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
        "overall": overall_grade({key: _grade(scores.get(key)) for key in SCORE_NAMES}),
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
