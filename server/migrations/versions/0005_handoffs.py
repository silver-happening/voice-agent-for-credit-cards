"""Requests passed on to a person.

Revision ID: 0005_handoffs
Revises: 0004_personas
Create Date: 2026-12-14

One row for every request the agent forwards: a card application, a callback,
a credit-limit review, an eligibility check, a service request, a complaint,
and so on. The table is new, so nothing existing changes.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0005_handoffs"
down_revision: str | Sequence[str] | None = "0004_personas"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "handoffs",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("call_id", sa.String(length=36), nullable=False),
        sa.Column("customer_id", sa.String(length=36), nullable=False),
        sa.Column("kind", sa.String(length=32), nullable=False),
        sa.Column("queue", sa.String(length=16), nullable=False),
        sa.Column("card_id", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("caller_question", sa.Text(), nullable=True),
        sa.Column("documents", postgresql.JSONB(), nullable=False),
        sa.Column("phone_e164", sa.Text(), nullable=True),
        sa.Column("email", sa.Text(), nullable=True),
        sa.Column("consent_contact", sa.Boolean(), nullable=False),
        sa.Column("preferred_time_text", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="new"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(
            ["call_id"], ["calls.call_id"], name="fk_handoffs_call_id", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["customer_id"], ["customers.id"], name="fk_handoffs_customer_id", ondelete="CASCADE"
        ),
    )
    op.create_index("ix_handoffs_status_created_at", "handoffs", ["status", "created_at"])
    op.create_index("ix_handoffs_call_id", "handoffs", ["call_id"])


def downgrade() -> None:
    op.drop_index("ix_handoffs_call_id", table_name="handoffs")
    op.drop_index("ix_handoffs_status_created_at", table_name="handoffs")
    op.drop_table("handoffs")
