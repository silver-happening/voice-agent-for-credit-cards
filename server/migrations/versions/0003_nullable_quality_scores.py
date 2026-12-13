"""Leave quality scores empty until a judge scores the call.

Revision ID: 0003_nullable_quality_scores
Revises: 0002_drop_storage_consent
Create Date: 2026-12-13

Reply time, figures, and rules can be stored without inventing a 1 to 5 grade.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_nullable_quality_scores"
down_revision: str | Sequence[str] | None = "0002_drop_storage_consent"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_COLUMNS = (
    "recommendation_fit",
    "clarity_brevity",
    "tone_empathy",
    "goal_progress",
    "language_match",
)


def upgrade() -> None:
    for name in _COLUMNS:
        op.alter_column("call_evals", name, existing_type=sa.Integer(), nullable=True)


def downgrade() -> None:
    for name in _COLUMNS:
        op.execute(f"UPDATE call_evals SET {name} = 1 WHERE {name} IS NULL")
        op.alter_column("call_evals", name, existing_type=sa.Integer(), nullable=False)
