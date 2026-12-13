"""Saved versions of the editable prompts.

Revision ID: 0006_prompt_versions
Revises: 0005_handoffs
Create Date: 2026-12-14

One row per save. The newest row for a key is the live text, and every row keeps
the text it replaced so the change log can show what changed. The table is new.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006_prompt_versions"
down_revision: str | Sequence[str] | None = "0005_handoffs"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "prompt_versions",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("key", sa.String(length=32), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("previous_body", sa.Text(), nullable=False),
        sa.Column("note", sa.Text(), nullable=False, server_default=""),
        sa.Column("author", sa.String(length=60), nullable=False, server_default="unknown"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("key", "version", name="uq_prompt_versions_key_version"),
    )
    op.create_index("ix_prompt_versions_key_created_at", "prompt_versions", ["key", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_prompt_versions_key_created_at", table_name="prompt_versions")
    op.drop_table("prompt_versions")
