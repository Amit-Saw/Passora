"""limit event capacity to the approved maximum

Revision ID: 4da93cb784a0
Revises: 03f007e38f11
"""

from collections.abc import Sequence

from alembic import op

revision: str = "4da93cb784a0"
down_revision: str | None = "03f007e38f11"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_events_total_capacity_maximum",
        "events",
        "total_capacity <= 1000000",
    )


def downgrade() -> None:
    op.drop_constraint("ck_events_total_capacity_maximum", "events", type_="check")
