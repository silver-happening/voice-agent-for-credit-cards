"""Drop the storage-consent gate.

Revision ID: 0002_drop_storage_consent
Revises: 0001_customer_memory
Create Date: 2026-12-12

Profile details are stored without a separate permission. Recording consent
stays on the call.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_drop_storage_consent"
down_revision: str | Sequence[str] | None = "0001_customer_memory"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("UPDATE customers SET profile = profile - 'consent_data_storage'")
    op.drop_column("customers", "consent_data_storage")


def downgrade() -> None:
    op.add_column(
        "customers",
        sa.Column(
            "consent_data_storage",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.alter_column("customers", "consent_data_storage", server_default=None)
