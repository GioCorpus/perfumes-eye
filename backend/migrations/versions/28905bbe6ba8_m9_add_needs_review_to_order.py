""""m9_add_needs_review_to_order"

Revision ID: 28905bbe6ba8
Revises: ddc60804e59c
Create Date: 2026-12-09 21:30:56.169650

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '28905bbe6ba8'
down_revision: Union[str, None] = 'ddc60804e59c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "orders",
        sa.Column(
            "needs_review",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
            default=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("orders", "needs_review")