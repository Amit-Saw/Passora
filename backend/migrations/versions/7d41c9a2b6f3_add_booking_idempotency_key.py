"""Add booking idempotency keys.

Revision ID: 7d41c9a2b6f3
Revises: c1645f90d3e2
Create Date: 2026-12-13
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "7d41c9a2b6f3"
down_revision: str | None = "c1645f90d3e2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "bookings",
        sa.Column("idempotency_key", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_unique_constraint(
        "uq_bookings_user_id_idempotency_key",
        "bookings",
        ["user_id", "idempotency_key"],
    )


def downgrade() -> None:
    op.drop_constraint("uq_bookings_user_id_idempotency_key", "bookings", type_="unique")
    op.drop_column("bookings", "idempotency_key")
