"""Repositories for customers, calls, leads, callbacks, and evals.

Callers own the transaction. These methods flush and do not commit.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, ValidationError
from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.contracts.call_eval_schema import CallEval
from cardagent.contracts.call_event_schema import CallEvent
from cardagent.contracts.call_schema import Call, EndReason, EvalStatus, Outcome, StageReached
from cardagent.contracts.callback_schema import Callback
from cardagent.contracts.customer_fact_schema import CustomerFact, Source
from cardagent.contracts.customer_profile_schema import CustomerProfile
from cardagent.contracts.customer_profile_schema import Source as ProfileSource
from cardagent.contracts.lead_schema import Lead
from cardagent.contracts.turn_schema import Turn
from cardagent.memory.models import (
    CallbackRow,
    CallEvalRow,
    CallEventRow,
    CallRow,
    CallSummaryRow,
    CustomerFactRow,
    CustomerRow,
    LeadRow,
    TurnRow,
)
from cardagent.memory.phone import indian_mobile_e164
from cardagent.memory.pii import redact_payload, redact_pii
from cardagent.transport.ids import is_uuid7, uuid7

_PHONE = re.compile(r"^\+[1-9]\d{6,14}$")
_FACT_SOURCES = frozenset({"stated", "inferred", "seed"})
_SKIPPED_FACT_KEYS = frozenset({"customer_id", "visitor_id", "updated_at", "consent_data_storage"})
_WRITABLE_PROFILE_FIELDS = frozenset(CustomerProfile.model_fields) - {
    "customer_id",
    "visitor_id",
    "updated_at",
}

MERGED_EVENT_TYPE = "customer.merged"


@dataclass(frozen=True)
class Customer:
    """A customer row plus the ``CustomerProfile`` document stored on it."""

    id: str
    visitor_id: str | None
    persona_id: str | None
    display_name: str | None
    phone_e164: str | None
    email: str | None
    profile: CustomerProfile
    consent_data_storage: bool
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class StoredEvent:
    """One ``call_events`` row. ``type`` is not limited to the C02 event union.

    ``customer.merged`` is recorded here and is not one of the pipeline event
    names in ``CallEvent``.
    """

    id: str
    call_id: str
    ts: datetime
    type: str
    payload: dict[str, Any]


def _require_uuid7(value: str, field: str) -> str:
    if not is_uuid7(value):
        raise ValueError(f"{field} must be a UUIDv7")
    return value


def _aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


def _empty_profile(customer_id: str, visitor_id: str | None, now: datetime) -> dict[str, Any]:
    profile = CustomerProfile.model_validate(
        {
            "customer_id": customer_id,
            "visitor_id": visitor_id,
            "source": ProfileSource.empty.value,
            "holds_hdfc_card": False,
            "consent_data_storage": False,
            "updated_at": now,
        }
    )
    return profile.model_dump(mode="json")


def _to_customer(row: CustomerRow) -> Customer:
    return Customer(
        id=row.id,
        visitor_id=row.visitor_id,
        persona_id=row.persona_id,
        display_name=row.display_name,
        phone_e164=row.phone_e164,
        email=row.email,
        profile=CustomerProfile.model_validate(row.profile),
        consent_data_storage=row.consent_data_storage,
        created_at=_aware(row.created_at),
        updated_at=_aware(row.updated_at),
    )


def _dump_profile(profile: CustomerProfile) -> dict[str, Any]:
    dumped = profile.model_dump(mode="json")
    if not isinstance(dumped, dict):
        raise TypeError("profile dump must be an object")
    return dumped


def _fact_value(value: object) -> str | float | bool | list[str]:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return [str(item) for item in value]
    import json

    return json.dumps(value, separators=(",", ":"), sort_keys=True, default=str)


def _confidence(source: str) -> float:
    if source == "inferred":
        return 0.75
    return 1.0


def _score(value: object) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise TypeError("a score cannot be a boolean")
    if isinstance(value, int):
        return value
    root = getattr(value, "root", None)
    if isinstance(root, int) and not isinstance(root, bool):
        return root
    raise TypeError(f"expected a score, got {type(value).__name__}")


def _to_call(row: CallRow) -> Call:
    payload: dict[str, Any] = {
        "call_id": row.call_id,
        "visitor_id": row.visitor_id,
        "started_at": _aware(row.started_at),
        "recommended_card_ids": row.recommended_card_ids,
        "stage_reached": row.stage_reached,
        "recording_consent": row.recording_consent,
        "llm_provider": row.llm_provider,
        "llm_model": row.llm_model,
        "stt_provider": row.stt_provider,
        "tts_provider": row.tts_provider,
        "eval_status": row.eval_status,
    }
    if row.customer_id is not None:
        payload["customer_id"] = row.customer_id
    if row.ended_at is not None:
        payload["ended_at"] = _aware(row.ended_at)
    if row.end_reason is not None:
        payload["end_reason"] = row.end_reason
    if row.outcome is not None:
        payload["outcome"] = row.outcome
    if row.detected_language is not None:
        payload["detected_language"] = row.detected_language
    if row.recording_path is not None:
        payload["recording_path"] = row.recording_path
    return Call.model_validate(payload)


def _to_turn(row: TurnRow) -> Turn:
    payload: dict[str, Any] = {
        "turn_id": row.turn_id,
        "call_id": row.call_id,
        "index": row.turn_index,
        "role": row.role,
        "text": row.text,
        "interrupted": row.interrupted,
        "started_at": _aware(row.started_at),
        "ended_at": _aware(row.ended_at),
        "guardrail_flags": row.guardrail_flags,
    }
    if row.spoken_text is not None:
        payload["spoken_text"] = row.spoken_text
    if row.metrics is not None:
        payload["metrics"] = row.metrics
    if row.retrieval is not None:
        payload["retrieval"] = row.retrieval
    return Turn.model_validate(payload)


def _to_lead(row: LeadRow) -> Lead:
    payload: dict[str, Any] = {
        "lead_id": row.lead_id,
        "customer_id": row.customer_id,
        "call_id": row.call_id,
        "card_id": row.card_id,
        "full_name": row.full_name,
        "phone_e164": row.phone_e164,
        "consent_contact": row.consent_contact,
        "consent_terms_disclosed": row.consent_terms_disclosed,
        "intent": row.intent,
        "status": row.status,
        "created_at": _aware(row.created_at),
    }
    if row.email is not None:
        payload["email"] = row.email
    if row.city is not None:
        payload["city"] = row.city
    return Lead.model_validate(payload)


def _to_callback(row: CallbackRow) -> Callback:
    return Callback.model_validate(
        {
            "callback_id": row.callback_id,
            "customer_id": row.customer_id,
            "call_id": row.call_id,
            "phone_e164": row.phone_e164,
            "scheduled_for": _aware(row.scheduled_for),
            "timezone": row.timezone,
            "topic": row.topic,
            "status": row.status,
            "created_at": _aware(row.created_at),
        }
    )


class CustomerRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, customer_id: str) -> Customer | None:
        row = await self._session.get(CustomerRow, customer_id)
        if row is None:
            return None
        return _to_customer(row)

    async def get_or_create_by_visitor(
        self,
        visitor_id: str,
        persona_id: str | None = None,
    ) -> Customer:
        """Return the customer for this browser visitor, creating one if needed."""
        _require_uuid7(visitor_id, "visitor_id")
        now = datetime.now(UTC)
        customer_id = uuid7()
        stmt = (
            pg_insert(CustomerRow)
            .values(
                id=customer_id,
                visitor_id=visitor_id,
                persona_id=persona_id,
                display_name=None,
                phone_e164=None,
                email=None,
                profile=_empty_profile(customer_id, visitor_id, now),
                consent_data_storage=False,
                created_at=now,
                updated_at=now,
            )
            .on_conflict_do_nothing(constraint="uq_customers_visitor_id")
        )
        await self._session.execute(stmt)
        row = await self._row_by_visitor(visitor_id)
        if row is None:
            raise RuntimeError(f"visitor {visitor_id} was not stored")
        if persona_id and row.persona_id is None:
            row.persona_id = persona_id
            await self._session.flush()
        return _to_customer(row)

    async def get_or_create_by_phone(
        self,
        phone: str,
        visitor_id: str,
        persona_id: str | None = None,
    ) -> Customer:
        """Return the customer for this mobile number, creating one if needed.

        The phone number is the identity. A second call with the same number
        returns the same customer, even from another browser.
        """
        normalized = indian_mobile_e164(phone)
        if normalized is None:
            raise ValueError("phone must be an Indian mobile number")
        _require_uuid7(visitor_id, "visitor_id")
        existing = await self._row_by_phone(normalized)
        if existing is not None:
            if persona_id and existing.persona_id is None:
                existing.persona_id = persona_id
                await self._session.flush()
            return _to_customer(existing)
        now = datetime.now(UTC)
        customer_id = uuid7()
        taken = await self._row_by_visitor(visitor_id)
        stored_visitor = None if taken is not None else visitor_id
        profile = _empty_profile(customer_id, stored_visitor, now)
        profile["phone_e164"] = normalized
        stmt = (
            pg_insert(CustomerRow)
            .values(
                id=customer_id,
                visitor_id=stored_visitor,
                persona_id=persona_id,
                display_name=None,
                phone_e164=normalized,
                email=None,
                profile=profile,
                consent_data_storage=False,
                created_at=now,
                updated_at=now,
            )
            .on_conflict_do_nothing(constraint="uq_customers_phone_e164")
        )
        await self._session.execute(stmt)
        row = await self._row_by_phone(normalized)
        if row is None:
            raise RuntimeError("phone was not stored")
        return _to_customer(row)

    async def find_by_phone(self, phone: str) -> Customer | None:
        normalized = indian_mobile_e164(phone)
        cleaned = normalized or phone.strip()
        if not _PHONE.fullmatch(cleaned):
            return None
        row = await self._row_by_phone(cleaned)
        if row is None:
            return None
        return _to_customer(row)

    async def merge_profile(
        self,
        customer_id: str,
        fields: Mapping[str, object],
        source: str,
        call_id: str | None,
    ) -> Customer:
        """Merge profile fields when storage consent is on.

        A phone that belongs to an older customer moves this visitor onto that
        customer. The older id is kept and a ``customer.merged`` event is
        written on ``call_id``. While consent is false, the supplied fields are
        not stored, profile fields and ``customer_facts`` are cleared, and the
        call transcript is redacted.
        """
        if source not in _FACT_SOURCES:
            raise ValueError(f"unknown fact source: {source}")
        unknown = set(fields) - _WRITABLE_PROFILE_FIELDS
        if unknown:
            raise ValueError(f"unknown profile fields: {', '.join(sorted(unknown))}")
        if call_id is not None:
            _require_uuid7(call_id, "call_id")
        row = await self._require_row(customer_id)
        if "consent_data_storage" in fields:
            flag = fields["consent_data_storage"]
            if not isinstance(flag, bool):
                raise ValueError("consent_data_storage must be a boolean")
            row.consent_data_storage = flag
        if not row.consent_data_storage:
            await self._decline(row, call_id)
            await self._session.flush()
            return _to_customer(row)

        phone = _phone_from_fields(fields)
        if phone is not None:
            row = await self._merge_phone(row, phone, call_id)
        await self._apply_fields(row, fields, source, call_id)
        await self._session.flush()
        return _to_customer(row)

    async def add_facts(
        self, customer_id: str, facts: Sequence[CustomerFact]
    ) -> list[CustomerFact]:
        """Insert facts. Returns an empty list when storage consent is false."""
        row = await self._require_row(customer_id)
        if not row.consent_data_storage:
            return []
        stored: list[CustomerFact] = []
        for fact in facts:
            created = await self._insert_fact(row.id, fact)
            stored.append(created)
        await self._session.flush()
        return stored

    async def _decline(self, row: CustomerRow, call_id: str | None) -> None:
        now = datetime.now(UTC)
        row.consent_data_storage = False
        row.display_name = None
        row.phone_e164 = None
        row.email = None
        row.profile = _empty_profile(row.id, row.visitor_id, now)
        row.updated_at = now
        await self._session.execute(
            delete(CustomerFactRow).where(CustomerFactRow.customer_id == row.id)
        )
        if call_id is not None:
            await CallRepo(self._session).anonymise(call_id)
            await self._session.execute(
                delete(CustomerFactRow).where(CustomerFactRow.call_id == call_id)
            )

    async def _apply_fields(
        self,
        row: CustomerRow,
        fields: Mapping[str, object],
        source: str,
        call_id: str | None,
    ) -> None:
        profile = dict(row.profile)
        for key, value in fields.items():
            if key == "consent_data_storage" or value is None:
                continue
            profile[key] = value
        now = datetime.now(UTC)
        profile["customer_id"] = row.id
        profile["visitor_id"] = row.visitor_id
        profile["consent_data_storage"] = True
        profile["updated_at"] = now
        try:
            validated = CustomerProfile.model_validate(profile)
        except ValidationError as exc:
            raise ValueError("profile fields are not a valid CustomerProfile") from exc
        dumped = _dump_profile(validated)
        previous = dict(row.profile)
        row.profile = dumped
        row.display_name = validated.display_name
        row.phone_e164 = validated.phone_e164
        row.email = str(validated.email) if validated.email is not None else None
        row.consent_data_storage = True
        row.updated_at = now
        for key, value in dumped.items():
            if key in _SKIPPED_FACT_KEYS or previous.get(key) == value:
                continue
            await self._insert_fact(
                row.id,
                CustomerFact(
                    key=key,
                    value=_fact_value(value),
                    source=Source(source),
                    confidence=_confidence(source),
                    call_id=call_id,
                    created_at=now,
                ),
            )

    async def _insert_fact(self, customer_id: str, fact: CustomerFact) -> CustomerFact:
        if fact.call_id is not None:
            _require_uuid7(fact.call_id, "call_id")
        row = CustomerFactRow(
            id=uuid7(),
            customer_id=customer_id,
            key=fact.key,
            value=fact.value,
            source=fact.source.value,
            confidence=fact.confidence,
            call_id=fact.call_id,
            created_at=_aware(fact.created_at),
        )
        self._session.add(row)
        return fact

    async def _merge_phone(
        self, current: CustomerRow, phone: str, call_id: str | None
    ) -> CustomerRow:
        if not _PHONE.fullmatch(phone):
            raise ValueError("phone_e164 must be an E.164 number")
        other = await self._row_by_phone(phone)
        if other is None or other.id == current.id:
            return current
        if call_id is not None:
            call = await self._session.get(CallRow, call_id)
            if call is None:
                raise LookupError(f"call {call_id} does not exist")
        current_key = (_aware(current.created_at), current.id)
        other_key = (_aware(other.created_at), other.id)
        if current_key <= other_key:
            survivor, duplicate = current, other
        else:
            survivor, duplicate = other, current
        visitor_id = current.visitor_id
        duplicate_id = duplicate.id
        duplicate.visitor_id = None
        duplicate.phone_e164 = None
        await self._session.flush()
        await self._reassign(duplicate_id, survivor.id)
        _fill_empty_profile(survivor, duplicate)
        if visitor_id is not None:
            survivor.visitor_id = visitor_id
            profile = dict(survivor.profile)
            profile["visitor_id"] = visitor_id
            profile["customer_id"] = survivor.id
            survivor.profile = profile
        await self._session.delete(duplicate)
        await self._session.flush()
        if call_id is not None:
            self._session.add(
                CallEventRow(
                    id=uuid7(),
                    call_id=call_id,
                    ts=datetime.now(UTC),
                    event_type=MERGED_EVENT_TYPE,
                    payload={
                        "from_customer_id": duplicate_id,
                        "into_customer_id": survivor.id,
                        "visitor_id": visitor_id,
                        "phone_e164": phone,
                    },
                )
            )
            await self._session.flush()
        return survivor

    async def _reassign(self, duplicate_id: str, survivor_id: str) -> None:
        for model, column in (
            (CustomerFactRow, CustomerFactRow.customer_id),
            (CallRow, CallRow.customer_id),
            (CallSummaryRow, CallSummaryRow.customer_id),
            (LeadRow, LeadRow.customer_id),
            (CallbackRow, CallbackRow.customer_id),
        ):
            await self._session.execute(
                update(model).where(column == duplicate_id).values(customer_id=survivor_id)
            )

    async def _require_row(self, customer_id: str) -> CustomerRow:
        _require_uuid7(customer_id, "customer_id")
        row = await self._session.get(CustomerRow, customer_id)
        if row is None:
            raise LookupError(f"customer {customer_id} does not exist")
        return row

    async def _row_by_visitor(self, visitor_id: str) -> CustomerRow | None:
        return await self._session.scalar(
            select(CustomerRow).where(CustomerRow.visitor_id == visitor_id)
        )

    async def _row_by_phone(self, phone: str) -> CustomerRow | None:
        return await self._session.scalar(
            select(CustomerRow).where(CustomerRow.phone_e164 == phone)
        )


def _phone_from_fields(fields: Mapping[str, object]) -> str | None:
    raw = fields.get("phone_e164")
    if raw is None:
        return None
    if not isinstance(raw, str):
        raise ValueError("phone_e164 must be a string")
    phone = raw.strip()
    if not phone:
        return None
    if not _PHONE.fullmatch(phone):
        raise ValueError("phone_e164 must be an E.164 number")
    return phone


def _fill_empty_profile(survivor: CustomerRow, duplicate: CustomerRow) -> None:
    profile = dict(survivor.profile)
    for key, value in dict(duplicate.profile).items():
        if key in {"customer_id", "visitor_id", "updated_at"}:
            continue
        if profile.get(key) is None and value is not None:
            profile[key] = value
    profile["customer_id"] = survivor.id
    survivor.profile = profile
    if survivor.display_name is None:
        survivor.display_name = duplicate.display_name
    if survivor.email is None:
        survivor.email = duplicate.email


class CallRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, call: Call) -> Call:
        """Insert a call. Without storage consent the row is not linked to the customer."""
        customer_id = call.customer_id
        if customer_id is not None:
            customer = await self._session.get(CustomerRow, customer_id)
            if customer is None:
                raise LookupError(f"customer {customer_id} does not exist")
            if not customer.consent_data_storage:
                customer_id = None
        body = call.model_dump(mode="json")
        row = CallRow(
            call_id=call.call_id,
            customer_id=customer_id,
            visitor_id=call.visitor_id,
            started_at=_aware(call.started_at),
            ended_at=_aware(call.ended_at) if call.ended_at is not None else None,
            end_reason=call.end_reason.value if call.end_reason is not None else None,
            outcome=call.outcome.value if call.outcome is not None else None,
            recommended_card_ids=list(body["recommended_card_ids"]),
            stage_reached=call.stage_reached.value,
            detected_language=(
                call.detected_language.value if call.detected_language is not None else None
            ),
            recording_consent=call.recording_consent.value,
            recording_path=call.recording_path,
            llm_provider=call.llm_provider,
            llm_model=call.llm_model,
            stt_provider=call.stt_provider,
            tts_provider=call.tts_provider,
            eval_status=call.eval_status.value,
        )
        self._session.add(row)
        await self._session.flush()
        return _to_call(row)

    async def finish(
        self,
        call_id: str,
        end_reason: str,
        outcome: str | None,
        stage_reached: str,
    ) -> Call:
        """Close a call and leave it pending for the eval worker."""
        _require_uuid7(call_id, "call_id")
        EndReason(end_reason)
        if outcome is not None:
            Outcome(outcome)
        StageReached(stage_reached)
        row = await self._require_call(call_id)
        row.end_reason = end_reason
        row.outcome = outcome
        row.stage_reached = stage_reached
        row.ended_at = datetime.now(UTC)
        row.eval_status = EvalStatus.pending.value
        await self._session.flush()
        return _to_call(row)

    async def add_turn(self, turn: Turn) -> Turn:
        """Insert a turn. The transcript is redacted when storage consent is false."""
        call = await self._require_call(turn.call_id)
        allowed = await self._storage_allowed(call)
        text = turn.text if allowed else redact_pii(turn.text)
        spoken = turn.spoken_text
        if spoken is not None and not allowed:
            spoken = redact_pii(spoken)
        body = turn.model_dump(mode="json")
        metrics = body.get("metrics")
        retrieval = body.get("retrieval")
        row = TurnRow(
            turn_id=turn.turn_id,
            call_id=turn.call_id,
            turn_index=turn.index,
            role=turn.role.value,
            text=text,
            spoken_text=spoken,
            interrupted=turn.interrupted,
            started_at=_aware(turn.started_at),
            ended_at=_aware(turn.ended_at),
            metrics=metrics if isinstance(metrics, dict) else None,
            retrieval=retrieval if isinstance(retrieval, dict) else None,
            guardrail_flags=list(body["guardrail_flags"]),
        )
        self._session.add(row)
        await self._session.flush()
        return _to_turn(row)

    async def add_events(self, batch: Sequence[CallEvent | StoredEvent]) -> int:
        """Insert a batch of events. Payloads are redacted when consent is false."""
        if not batch:
            return 0
        allowed_by_call: dict[str, bool] = {}
        rows: list[CallEventRow] = []
        for event in batch:
            event_id, call_id, ts, event_type, payload = _event_parts(event)
            if call_id not in allowed_by_call:
                call = await self._require_call(call_id)
                allowed_by_call[call_id] = await self._storage_allowed(call)
            if not allowed_by_call[call_id]:
                payload = redact_payload(payload)
            rows.append(
                CallEventRow(
                    id=event_id,
                    call_id=call_id,
                    ts=_aware(ts),
                    event_type=event_type,
                    payload=payload,
                )
            )
        self._session.add_all(rows)
        await self._session.flush()
        return len(rows)

    async def pending_evals(self, limit: int) -> list[Call]:
        """Claim finished calls waiting for eval.

        Rows are locked with ``FOR UPDATE SKIP LOCKED`` and marked ``running``
        in this transaction. A second worker skips anything this transaction
        still holds.
        """
        if limit < 0:
            raise ValueError("limit must be zero or greater")
        if limit == 0:
            return []
        stmt = (
            select(CallRow)
            .where(
                CallRow.eval_status == EvalStatus.pending.value,
                CallRow.ended_at.is_not(None),
            )
            .order_by(CallRow.started_at, CallRow.call_id)
            .limit(limit)
            .with_for_update(skip_locked=True)
        )
        rows = list(await self._session.scalars(stmt))
        for row in rows:
            row.eval_status = EvalStatus.running.value
        await self._session.flush()
        return [_to_call(row) for row in rows]

    async def anonymise(self, call_id: str) -> None:
        """Drop the customer link and redact transcript text for one call."""
        call = await self._session.get(CallRow, call_id)
        if call is None:
            return
        call.customer_id = None
        turns = await self._session.scalars(select(TurnRow).where(TurnRow.call_id == call_id))
        for turn in turns:
            turn.text = redact_pii(turn.text)
            if turn.spoken_text is not None:
                turn.spoken_text = redact_pii(turn.spoken_text)
        events = await self._session.scalars(
            select(CallEventRow).where(CallEventRow.call_id == call_id)
        )
        for event in events:
            event.payload = redact_payload(event.payload)
        summary = await self._session.get(CallSummaryRow, call_id)
        if summary is not None:
            summary.summary = redact_pii(summary.summary)
            summary.facts_extracted = []
            if summary.next_step is not None:
                summary.next_step = redact_pii(summary.next_step)

    async def _storage_allowed(self, call: CallRow) -> bool:
        if call.customer_id is not None:
            customer = await self._session.get(CustomerRow, call.customer_id)
            return bool(customer and customer.consent_data_storage)
        customer = await self._session.scalar(
            select(CustomerRow).where(CustomerRow.visitor_id == call.visitor_id)
        )
        if customer is None:
            return False
        return customer.consent_data_storage

    async def _require_call(self, call_id: str) -> CallRow:
        _require_uuid7(call_id, "call_id")
        call = await self._session.get(CallRow, call_id)
        if call is None:
            raise LookupError(f"call {call_id} does not exist")
        return call


def _event_parts(event: CallEvent | StoredEvent) -> tuple[str, str, datetime, str, dict[str, Any]]:
    if isinstance(event, StoredEvent):
        return event.id, event.call_id, event.ts, event.type, dict(event.payload)
    inner = event.root
    payload = inner.payload
    dumped = payload.model_dump(mode="json") if isinstance(payload, BaseModel) else dict(payload)
    if not isinstance(dumped, dict):
        raise TypeError("event payload must be an object")
    return inner.event_id, inner.call_id, inner.ts, str(inner.type), dumped


class LeadRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_idempotent(self, lead: Lead) -> Lead:
        """Insert a lead. A second insert for the same call and card returns the first."""
        values = {
            "lead_id": lead.lead_id,
            "customer_id": lead.customer_id,
            "call_id": lead.call_id,
            "card_id": lead.card_id,
            "full_name": lead.full_name,
            "phone_e164": lead.phone_e164,
            "email": str(lead.email) if lead.email is not None else None,
            "city": lead.city,
            "consent_contact": True,
            "consent_terms_disclosed": True,
            "intent": lead.intent.value,
            "status": lead.status.value,
            "created_at": _aware(lead.created_at),
        }
        stmt = (
            pg_insert(LeadRow)
            .values(**values)
            .on_conflict_do_nothing(constraint="uq_leads_call_id_card_id")
        )
        await self._session.execute(stmt)
        row = await self._session.scalar(
            select(LeadRow).where(
                LeadRow.call_id == lead.call_id,
                LeadRow.card_id == lead.card_id,
            )
        )
        if row is None:
            raise RuntimeError("lead insert did not store a row")
        return _to_lead(row)


class CallbackRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, callback: Callback) -> Callback:
        row = CallbackRow(
            callback_id=callback.callback_id,
            customer_id=callback.customer_id,
            call_id=callback.call_id,
            phone_e164=callback.phone_e164,
            scheduled_for=_aware(callback.scheduled_for),
            timezone=callback.timezone,
            topic=callback.topic,
            status=callback.status.value,
            created_at=_aware(callback.created_at),
        )
        self._session.add(row)
        await self._session.flush()
        return _to_callback(row)


class EvalRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def upsert(self, evaluation: CallEval) -> CallEval:
        """Insert or replace the eval for a call, including the aggregate columns."""
        document = evaluation.model_dump(mode="json")
        total = evaluation.fact_accuracy.claims_total
        correct = evaluation.fact_accuracy.claims_correct
        accuracy = None if total == 0 else correct / total
        scores = evaluation.scores
        values: dict[str, Any] = {
            "call_id": evaluation.call_id,
            "document": document,
            "v2v_p50": evaluation.latency.v2v_p50,
            "v2v_p95": evaluation.latency.v2v_p95,
            "fact_accuracy": accuracy,
            "compliance_passed": evaluation.compliance.passed,
            "needs_discovery": _score(scores.needs_discovery),
            "recommendation_fit": _score(scores.recommendation_fit),
            "objection_handling": _score(scores.objection_handling),
            "clarity_brevity": _score(scores.clarity_brevity),
            "tone_empathy": _score(scores.tone_empathy),
            "goal_progress": _score(scores.goal_progress),
            "language_match": _score(scores.language_match),
            "outcome": evaluation.outcome.value,
        }
        stmt = pg_insert(CallEvalRow).values(
            call_id=values["call_id"],
            document=values["document"],
            v2v_p50=values["v2v_p50"],
            v2v_p95=values["v2v_p95"],
            fact_accuracy=values["fact_accuracy"],
            compliance_passed=values["compliance_passed"],
            needs_discovery=values["needs_discovery"],
            recommendation_fit=values["recommendation_fit"],
            objection_handling=values["objection_handling"],
            clarity_brevity=values["clarity_brevity"],
            tone_empathy=values["tone_empathy"],
            goal_progress=values["goal_progress"],
            language_match=values["language_match"],
            outcome=values["outcome"],
        )
        # The JSONB column is named eval. The ORM attribute is document.
        excluded = stmt.excluded
        updates = {
            "eval": excluded["eval"],
            "v2v_p50": excluded["v2v_p50"],
            "v2v_p95": excluded["v2v_p95"],
            "fact_accuracy": excluded["fact_accuracy"],
            "compliance_passed": excluded["compliance_passed"],
            "needs_discovery": excluded["needs_discovery"],
            "recommendation_fit": excluded["recommendation_fit"],
            "objection_handling": excluded["objection_handling"],
            "clarity_brevity": excluded["clarity_brevity"],
            "tone_empathy": excluded["tone_empathy"],
            "goal_progress": excluded["goal_progress"],
            "language_match": excluded["language_match"],
            "outcome": excluded["outcome"],
        }
        stmt = stmt.on_conflict_do_update(index_elements=["call_id"], set_=updates)
        await self._session.execute(stmt)
        await self._session.flush()
        return evaluation
