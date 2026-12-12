"""Customer memory tables.

Revision ID: 0001_customer_memory
Revises:
Create Date: 2026-12-12

"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_customer_memory"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("visitor_id", sa.String(length=36), nullable=True),
        sa.Column("persona_id", sa.Text(), nullable=True),
        sa.Column("display_name", sa.Text(), nullable=True),
        sa.Column("phone_e164", sa.Text(), nullable=True),
        sa.Column("email", sa.Text(), nullable=True),
        sa.Column("profile", postgresql.JSONB(), nullable=False),
        sa.Column(
            "consent_data_storage",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint("visitor_id", name="uq_customers_visitor_id"),
        sa.UniqueConstraint("phone_e164", name="uq_customers_phone_e164"),
    )
    op.create_table(
        "calls",
        sa.Column("call_id", sa.String(length=36), primary_key=True),
        sa.Column("customer_id", sa.String(length=36), nullable=True),
        sa.Column("visitor_id", sa.String(length=36), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("end_reason", sa.String(length=32), nullable=True),
        sa.Column("outcome", sa.String(length=32), nullable=True),
        sa.Column("recommended_card_ids", postgresql.JSONB(), nullable=False),
        sa.Column("stage_reached", sa.String(length=32), nullable=False),
        sa.Column("detected_language", sa.String(length=16), nullable=True),
        sa.Column("recording_consent", sa.String(length=16), nullable=False),
        sa.Column("recording_path", sa.Text(), nullable=True),
        sa.Column("llm_provider", sa.Text(), nullable=False),
        sa.Column("llm_model", sa.Text(), nullable=False),
        sa.Column("stt_provider", sa.Text(), nullable=False),
        sa.Column("tts_provider", sa.Text(), nullable=False),
        sa.Column("eval_status", sa.String(length=16), nullable=False),
        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.id"],
            name="fk_calls_customer_id",
            ondelete="SET NULL",
        ),
    )
    op.create_index("ix_calls_started_at", "calls", ["started_at"])
    op.create_table(
        "customer_facts",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("customer_id", sa.String(length=36), nullable=False),
        sa.Column("key", sa.Text(), nullable=False),
        sa.Column("value", postgresql.JSONB(), nullable=False),
        sa.Column("source", sa.String(length=16), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("call_id", sa.String(length=36), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.id"],
            name="fk_customer_facts_customer_id",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["call_id"],
            ["calls.call_id"],
            name="fk_customer_facts_call_id",
            ondelete="SET NULL",
        ),
    )
    op.create_index(
        "ix_customer_facts_customer_id_key",
        "customer_facts",
        ["customer_id", "key"],
    )
    op.create_table(
        "turns",
        sa.Column("turn_id", sa.String(length=36), primary_key=True),
        sa.Column("call_id", sa.String(length=36), nullable=False),
        sa.Column("index", sa.Integer(), nullable=False),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("spoken_text", sa.Text(), nullable=True),
        sa.Column("interrupted", sa.Boolean(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metrics", postgresql.JSONB(), nullable=True),
        sa.Column("retrieval", postgresql.JSONB(), nullable=True),
        sa.Column("guardrail_flags", postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(
            ["call_id"],
            ["calls.call_id"],
            name="fk_turns_call_id",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_turns_call_id_index", "turns", ["call_id", "index"])
    op.create_table(
        "call_events",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("call_id", sa.String(length=36), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("type", sa.String(length=64), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(
            ["call_id"],
            ["calls.call_id"],
            name="fk_call_events_call_id",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_call_events_call_id_ts", "call_events", ["call_id", "ts"])
    op.create_index("ix_call_events_type_ts", "call_events", ["type", "ts"])
    op.create_table(
        "call_summaries",
        sa.Column("call_id", sa.String(length=36), primary_key=True),
        sa.Column("customer_id", sa.String(length=36), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("facts_extracted", postgresql.JSONB(), nullable=False),
        sa.Column("next_step", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["call_id"],
            ["calls.call_id"],
            name="fk_call_summaries_call_id",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.id"],
            name="fk_call_summaries_customer_id",
            ondelete="CASCADE",
        ),
    )
    op.create_table(
        "leads",
        sa.Column("lead_id", sa.String(length=36), primary_key=True),
        sa.Column("customer_id", sa.String(length=36), nullable=False),
        sa.Column("call_id", sa.String(length=36), nullable=False),
        sa.Column("card_id", sa.Text(), nullable=False),
        sa.Column("full_name", sa.Text(), nullable=False),
        sa.Column("phone_e164", sa.Text(), nullable=False),
        sa.Column("email", sa.Text(), nullable=True),
        sa.Column("city", sa.Text(), nullable=True),
        sa.Column("consent_contact", sa.Boolean(), nullable=False),
        sa.Column("consent_terms_disclosed", sa.Boolean(), nullable=False),
        sa.Column("intent", sa.String(length=16), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.id"],
            name="fk_leads_customer_id",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["call_id"],
            ["calls.call_id"],
            name="fk_leads_call_id",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("call_id", "card_id", name="uq_leads_call_id_card_id"),
    )
    op.create_table(
        "callbacks",
        sa.Column("callback_id", sa.String(length=36), primary_key=True),
        sa.Column("customer_id", sa.String(length=36), nullable=False),
        sa.Column("call_id", sa.String(length=36), nullable=False),
        sa.Column("phone_e164", sa.Text(), nullable=False),
        sa.Column("scheduled_for", sa.DateTime(timezone=True), nullable=False),
        sa.Column("timezone", sa.Text(), nullable=False),
        sa.Column("topic", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.id"],
            name="fk_callbacks_customer_id",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["call_id"],
            ["calls.call_id"],
            name="fk_callbacks_call_id",
            ondelete="CASCADE",
        ),
    )
    op.create_table(
        "call_evals",
        sa.Column("call_id", sa.String(length=36), primary_key=True),
        sa.Column("eval", postgresql.JSONB(), nullable=False),
        sa.Column("v2v_p50", sa.Float(), nullable=False),
        sa.Column("v2v_p95", sa.Float(), nullable=False),
        sa.Column("fact_accuracy", sa.Float(), nullable=True),
        sa.Column("compliance_passed", sa.Boolean(), nullable=False),
        sa.Column("needs_discovery", sa.Integer(), nullable=True),
        sa.Column("recommendation_fit", sa.Integer(), nullable=False),
        sa.Column("objection_handling", sa.Integer(), nullable=True),
        sa.Column("clarity_brevity", sa.Integer(), nullable=False),
        sa.Column("tone_empathy", sa.Integer(), nullable=False),
        sa.Column("goal_progress", sa.Integer(), nullable=False),
        sa.Column("language_match", sa.Integer(), nullable=False),
        sa.Column("outcome", sa.String(length=32), nullable=False),
        sa.ForeignKeyConstraint(
            ["call_id"],
            ["calls.call_id"],
            name="fk_call_evals_call_id",
            ondelete="CASCADE",
        ),
    )


def downgrade() -> None:
    op.drop_table("call_evals")
    op.drop_table("callbacks")
    op.drop_table("leads")
    op.drop_table("call_summaries")
    op.drop_table("call_events")
    op.drop_table("turns")
    op.drop_table("customer_facts")
    op.drop_index("ix_calls_started_at", table_name="calls")
    op.drop_table("calls")
    op.drop_table("customers")
