"""Add optional event presentation metadata.

Revision ID: 8a4e61c0d2b7
Revises: 4da93cb784a0
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "8a4e61c0d2b7"
down_revision: str | None = "4da93cb784a0"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("events", sa.Column("description", sa.Text(), nullable=True))
    op.add_column("events", sa.Column("image_url", sa.String(500), nullable=True))
    op.add_column("events", sa.Column("banner_url", sa.String(500), nullable=True))
    op.add_column("events", sa.Column("image_alt", sa.String(300), nullable=True))
    op.add_column("events", sa.Column("image_source", sa.String(100), nullable=True))
    op.add_column("events", sa.Column("image_source_url", sa.String(500), nullable=True))
    op.add_column("events", sa.Column("image_credit", sa.String(200), nullable=True))
    op.add_column(
        "events", sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.false())
    )


def downgrade() -> None:
    for name in (
        "is_demo",
        "image_credit",
        "image_source_url",
        "image_source",
        "image_alt",
        "banner_url",
        "image_url",
        "description",
    ):
        op.drop_column("events", name)
