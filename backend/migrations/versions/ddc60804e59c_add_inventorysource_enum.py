"""add_inventorysource_enum

Revision ID: ddc60804e59c
Revises: m8_001
Create Date: 2026-12-06 18:14:56.522986
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ddc60804e59c'
down_revision: Union[str, None] = 'm8_001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create the inventorysource enum type
    inventory_source_enum = sa.Enum('OWN_STOCK', 'SUPPLIER_STOCK', 'MADE_TO_ORDER', name='inventorysource')
    inventory_source_enum.create(op.get_bind(), checkfirst=True)
    
    # Alter the product_variants table to use the enum type
    with op.batch_alter_table('product_variants') as batch_op:
        batch_op.alter_column(
            'inventory_source',
            existing_type=sa.String(length=20),
            type_=sa.Enum('OWN_STOCK', 'SUPPLIER_STOCK', 'MADE_TO_ORDER', name='inventorysource'),
            existing_nullable=False,
            postgresql_using="inventory_source::inventorysource"
        )


def downgrade() -> None:
    with op.batch_alter_table('product_variants') as batch_op:
        batch_op.alter_column(
            'inventory_source',
            existing_type=sa.Enum('OWN_STOCK', 'SUPPLIER_STOCK', 'MADE_TO_ORDER', name='inventorysource'),
            type_=sa.String(length=20),
            existing_nullable=False
        )
    
    # Drop the enum type
    inventory_source_enum = sa.Enum('OWN_STOCK', 'SUPPLIER_STOCK', 'MADE_TO_ORDER', name='inventorysource')
    inventory_source_enum.drop(op.get_bind(), checkfirst=True)
