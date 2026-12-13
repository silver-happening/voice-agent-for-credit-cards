"""Store the demo personas in the database.

Revision ID: 0004_personas
Revises: 0003_nullable_quality_scores
Create Date: 2026-12-14

Each row holds one test caller: who they are, what the bank record says, and
the tester notes. The call page lists them, and a call started as one of them
loads that record.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004_personas"
down_revision: str | Sequence[str] | None = "0003_nullable_quality_scores"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "personas",
        sa.Column("persona_id", sa.Text(), primary_key=True),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )


def downgrade() -> None:
    op.drop_table("personas")
