"""SQLAlchemy models for C11. Column shapes follow the C02 contracts.

``customers.profile`` stores a ``CustomerProfile`` document. ``turns.metrics``
stores ``TurnMetrics``. ``call_evals.eval`` stores a ``CallEval`` document, with
the latency, accuracy, compliance, outcome, and score fields copied onto
columns for later aggregates. ``language_match`` is included because it is a
score on the current ``CallEval`` contract.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


def _now() -> datetime:
    from datetime import UTC

    return datetime.now(UTC)


class CustomerRow(Base):
    __tablename__ = "customers"
    __table_args__ = (
        UniqueConstraint("visitor_id", name="uq_customers_visitor_id"),
        UniqueConstraint("phone_e164", name="uq_customers_phone_e164"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    visitor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    persona_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    display_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    phone_e164: Mapped[str | None] = mapped_column(Text, nullable=True)
    email: Mapped[str | None] = mapped_column(Text, nullable=True)
    profile: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )


class CustomerFactRow(Base):
    __tablename__ = "customer_facts"
    __table_args__ = (Index("ix_customer_facts_customer_id_key", "customer_id", "key"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    customer_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("customers.id", name="fk_customer_facts_customer_id", ondelete="CASCADE"),
        nullable=False,
    )
    key: Mapped[str] = mapped_column(Text, nullable=False)
    value: Mapped[Any] = mapped_column(JSONB, nullable=False)
    source: Mapped[str] = mapped_column(String(16), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    call_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("calls.call_id", name="fk_customer_facts_call_id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )


class CallRow(Base):
    __tablename__ = "calls"
    __table_args__ = (Index("ix_calls_started_at", "started_at"),)

    call_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    customer_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("customers.id", name="fk_calls_customer_id", ondelete="SET NULL"),
        nullable=True,
    )
    visitor_id: Mapped[str] = mapped_column(String(36), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    end_reason: Mapped[str | None] = mapped_column(String(32), nullable=True)
    outcome: Mapped[str | None] = mapped_column(String(32), nullable=True)
    recommended_card_ids: Mapped[list[Any]] = mapped_column(JSONB, nullable=False)
    stage_reached: Mapped[str] = mapped_column(String(32), nullable=False)
    detected_language: Mapped[str | None] = mapped_column(String(16), nullable=True)
    recording_consent: Mapped[str] = mapped_column(String(16), nullable=False)
    recording_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    llm_provider: Mapped[str] = mapped_column(Text, nullable=False)
    llm_model: Mapped[str] = mapped_column(Text, nullable=False)
    stt_provider: Mapped[str] = mapped_column(Text, nullable=False)
    tts_provider: Mapped[str] = mapped_column(Text, nullable=False)
    eval_status: Mapped[str] = mapped_column(String(16), nullable=False)


class TurnRow(Base):
    __tablename__ = "turns"
    __table_args__ = (Index("ix_turns_call_id_index", "call_id", "index"),)

    turn_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    call_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("calls.call_id", name="fk_turns_call_id", ondelete="CASCADE"),
        nullable=False,
    )
    turn_index: Mapped[int] = mapped_column("index", Integer, nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    spoken_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    interrupted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    metrics: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    retrieval: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    guardrail_flags: Mapped[list[Any]] = mapped_column(JSONB, nullable=False)


class CallEventRow(Base):
    __tablename__ = "call_events"
    __table_args__ = (
        Index("ix_call_events_call_id_ts", "call_id", "ts"),
        Index("ix_call_events_type_ts", "type", "ts"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    call_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("calls.call_id", name="fk_call_events_call_id", ondelete="CASCADE"),
        nullable=False,
    )
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    event_type: Mapped[str] = mapped_column("type", String(64), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)


class CallSummaryRow(Base):
    __tablename__ = "call_summaries"

    call_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("calls.call_id", name="fk_call_summaries_call_id", ondelete="CASCADE"),
        primary_key=True,
    )
    customer_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("customers.id", name="fk_call_summaries_customer_id", ondelete="CASCADE"),
        nullable=False,
    )
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    facts_extracted: Mapped[list[Any]] = mapped_column(JSONB, nullable=False)
    next_step: Mapped[str | None] = mapped_column(Text, nullable=True)


class LeadRow(Base):
    __tablename__ = "leads"
    __table_args__ = (UniqueConstraint("call_id", "card_id", name="uq_leads_call_id_card_id"),)

    lead_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    customer_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("customers.id", name="fk_leads_customer_id", ondelete="CASCADE"),
        nullable=False,
    )
    call_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("calls.call_id", name="fk_leads_call_id", ondelete="CASCADE"),
        nullable=False,
    )
    card_id: Mapped[str] = mapped_column(Text, nullable=False)
    full_name: Mapped[str] = mapped_column(Text, nullable=False)
    phone_e164: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str | None] = mapped_column(Text, nullable=True)
    city: Mapped[str | None] = mapped_column(Text, nullable=True)
    consent_contact: Mapped[bool] = mapped_column(Boolean, nullable=False)
    consent_terms_disclosed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    intent: Mapped[str] = mapped_column(String(16), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class CallbackRow(Base):
    __tablename__ = "callbacks"

    callback_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    customer_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("customers.id", name="fk_callbacks_customer_id", ondelete="CASCADE"),
        nullable=False,
    )
    call_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("calls.call_id", name="fk_callbacks_call_id", ondelete="CASCADE"),
        nullable=False,
    )
    phone_e164: Mapped[str] = mapped_column(Text, nullable=False)
    scheduled_for: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    timezone: Mapped[str] = mapped_column(Text, nullable=False)
    topic: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class CallEvalRow(Base):
    """``eval`` is the full ``CallEval`` document. The other columns are copies."""

    __tablename__ = "call_evals"

    call_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("calls.call_id", name="fk_call_evals_call_id", ondelete="CASCADE"),
        primary_key=True,
    )
    document: Mapped[dict[str, Any]] = mapped_column("eval", JSONB, nullable=False)
    v2v_p50: Mapped[float] = mapped_column(Float, nullable=False)
    v2v_p95: Mapped[float] = mapped_column(Float, nullable=False)
    fact_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    compliance_passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    needs_discovery: Mapped[int | None] = mapped_column(Integer, nullable=True)
    recommendation_fit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    objection_handling: Mapped[int | None] = mapped_column(Integer, nullable=True)
    clarity_brevity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tone_empathy: Mapped[int | None] = mapped_column(Integer, nullable=True)
    goal_progress: Mapped[int | None] = mapped_column(Integer, nullable=True)
    language_match: Mapped[int | None] = mapped_column(Integer, nullable=True)
    outcome: Mapped[str] = mapped_column(String(32), nullable=False)


class PersonaRow(Base):
    """One test caller. ``data`` is the seed row, tester notes included."""

    __tablename__ = "personas"

    persona_id: Mapped[str] = mapped_column(Text, primary_key=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )


class HandoffRow(Base):
    """A request passed on to a person: a lead, a callback, a limit review and so on."""

    __tablename__ = "handoffs"
    __table_args__ = (
        Index("ix_handoffs_status_created_at", "status", "created_at"),
        Index("ix_handoffs_call_id", "call_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    call_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("calls.call_id", name="fk_handoffs_call_id", ondelete="CASCADE"),
        nullable=False,
    )
    customer_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("customers.id", name="fk_handoffs_customer_id", ondelete="CASCADE"),
        nullable=False,
    )
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    queue: Mapped[str] = mapped_column(String(16), nullable=False)
    card_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    caller_question: Mapped[str | None] = mapped_column(Text, nullable=True)
    documents: Mapped[list[Any]] = mapped_column(JSONB, nullable=False)
    phone_e164: Mapped[str | None] = mapped_column(Text, nullable=True)
    email: Mapped[str | None] = mapped_column(Text, nullable=True)
    consent_contact: Mapped[bool] = mapped_column(Boolean, nullable=False)
    preferred_time_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="new")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )


class PromptVersionRow(Base):
    """One saved version of an editable prompt. The newest per key is live."""

    __tablename__ = "prompt_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    key: Mapped[str] = mapped_column(String(32), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    previous_body: Mapped[str] = mapped_column(Text, nullable=False)
    note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    author: Mapped[str] = mapped_column(String(60), nullable=False, default="unknown")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )
