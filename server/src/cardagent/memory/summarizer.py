"""Store a call summary that a caller has already produced.

The C14 worker is the component that asks an eval model for the summary.
This module does not call a model and does not read an API key. Facts are
written only when ``consent_data_storage`` is true.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.contracts.customer_fact_schema import CustomerFact, Source
from cardagent.memory.models import CallRow, CallSummaryRow, CustomerFactRow, CustomerRow
from cardagent.memory.pii import redact_pii
from cardagent.transport.ids import is_uuid7

_WORDS = re.compile(r"\S+")
_SUMMARY_WORD_LIMIT = 60


class ExtractedFact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str = Field(min_length=1)
    value: str | float | bool | list[str]
    confidence: float = Field(ge=0.0, le=1.0)


class ProducedSummary(BaseModel):
    """The object the eval worker hands over. ``summary`` is at most 60 words."""

    model_config = ConfigDict(extra="forbid")

    summary: str
    facts_extracted: list[ExtractedFact]
    next_step: str | None = None


def summary_word_count(summary: str) -> int:
    return len(_WORDS.findall(summary))


def require_summary(summary: str) -> str:
    text = summary.strip()
    if not text:
        raise ValueError("summary is empty")
    count = summary_word_count(text)
    if count > _SUMMARY_WORD_LIMIT:
        raise ValueError(f"summary must be {_SUMMARY_WORD_LIMIT} words or fewer")
    return text


def _checked_facts(facts: Sequence[ExtractedFact | Mapping[str, object]]) -> list[ExtractedFact]:
    parsed: list[ExtractedFact] = []
    for fact in facts:
        if isinstance(fact, ExtractedFact):
            parsed.append(fact)
            continue
        try:
            parsed.append(ExtractedFact.model_validate(dict(fact)))
        except ValidationError as exc:
            raise ValueError("facts_extracted item is not a valid fact") from exc
    return parsed


async def store_call_summary(
    session: AsyncSession,
    call_id: str,
    customer_id: str,
    produced: ProducedSummary | Mapping[str, object],
) -> None:
    """Upsert ``call_summaries`` and, when consent allows, the extracted facts."""
    if not is_uuid7(call_id):
        raise ValueError("call_id must be a UUIDv7")
    if not is_uuid7(customer_id):
        raise ValueError("customer_id must be a UUIDv7")
    if isinstance(produced, ProducedSummary):
        draft = produced
    else:
        try:
            draft = ProducedSummary.model_validate(dict(produced))
        except ValidationError as exc:
            raise ValueError("produced summary is not valid") from exc
    summary = require_summary(draft.summary)
    facts = _checked_facts(draft.facts_extracted)
    next_step = draft.next_step.strip() if isinstance(draft.next_step, str) else None
    if next_step == "":
        next_step = None

    customer = await session.get(CustomerRow, customer_id)
    if customer is None:
        raise LookupError(f"customer {customer_id} does not exist")
    call = await session.get(CallRow, call_id)
    if call is None:
        raise LookupError(f"call {call_id} does not exist")

    consent = customer.consent_data_storage
    stored_facts: list[dict[str, Any]]
    if consent:
        stored_facts = [fact.model_dump(mode="json") for fact in facts]
    else:
        summary = redact_pii(summary)
        if next_step is not None:
            next_step = redact_pii(next_step)
        stored_facts = []

    await session.execute(
        delete(CustomerFactRow).where(
            CustomerFactRow.customer_id == customer_id,
            CustomerFactRow.call_id == call_id,
            CustomerFactRow.source == Source.inferred.value,
        )
    )
    if consent and facts:
        from cardagent.memory.repos import CustomerRepo

        now = datetime.now(UTC)
        await CustomerRepo(session).add_facts(
            customer_id,
            [
                CustomerFact(
                    key=fact.key,
                    value=fact.value,
                    source=Source.inferred,
                    confidence=fact.confidence,
                    call_id=call_id,
                    created_at=now,
                )
                for fact in facts
            ],
        )

    values = {
        "call_id": call_id,
        "customer_id": customer_id,
        "summary": summary,
        "facts_extracted": stored_facts,
        "next_step": next_step,
    }
    stmt = pg_insert(CallSummaryRow).values(**values)
    stmt = stmt.on_conflict_do_update(
        index_elements=["call_id"],
        set_={
            "customer_id": stmt.excluded.customer_id,
            "summary": stmt.excluded.summary,
            "facts_extracted": stmt.excluded.facts_extracted,
            "next_step": stmt.excluded.next_step,
        },
    )
    await session.execute(stmt)
    await session.flush()
