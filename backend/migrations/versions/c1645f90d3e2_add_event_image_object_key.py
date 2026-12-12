"""Store a private object key for administrator-uploaded event images.

Revision ID: c1645f90d3e2
Revises: 8a4e61c0d2b7
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c1645f90d3e2"
down_revision: str | None = "8a4e61c0d2b7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("events", sa.Column("image_object_key", sa.String(512), nullable=True))


def downgrade() -> None:
    op.drop_column("events", "image_object_key")
