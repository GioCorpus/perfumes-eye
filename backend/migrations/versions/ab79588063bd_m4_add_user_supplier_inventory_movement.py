"""m4_add_user_supplier_inventory_movement

Revision ID: ab79588063bd
Revises: 9fcf017eb251
Create Date: 2026-11-29 17:38:28.833358

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ab79588063bd'
down_revision: Union[str, None] = '9fcf017eb251'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=200), nullable=True),
        sa.Column('role', sa.String(length=20), nullable=False, server_default='customer'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('is_superuser', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.Column('updated_at', sa.String(length=30), nullable=False),
        sa.Column('last_login_at', sa.String(length=30), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=False)
    op.create_index(op.f('ix_users_role'), 'users', ['role'], unique=False)

    # Create suppliers table
    op.create_table(
        'suppliers',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('slug', sa.String(length=220), nullable=False),
        sa.Column('contact_name', sa.String(length=200), nullable=True),
        sa.Column('contact_email', sa.String(length=255), nullable=True),
        sa.Column('contact_phone', sa.String(length=50), nullable=True),
        sa.Column('address', sa.Text(), nullable=True),
        sa.Column('tax_id', sa.String(length=50), nullable=True),
        sa.Column('payment_terms', sa.String(length=100), nullable=True),
        sa.Column('currency', sa.String(length=3), nullable=False, server_default='MXN'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('is_preferred', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.Column('updated_at', sa.String(length=30), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        sa.UniqueConstraint('slug'),
    )
    op.create_index(op.f('ix_suppliers_name'), 'suppliers', ['name'], unique=False)
    op.create_index(op.f('ix_suppliers_slug'), 'suppliers', ['slug'], unique=False)
    op.create_index(op.f('ix_suppliers_is_active'), 'suppliers', ['is_active'], unique=False)
# Create inventory_movements table
    op.create_table(
        'inventory_movements',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('variant_id', sa.Integer(), nullable=False),
        sa.Column('movement_type', sa.String(length=30), nullable=False),
        sa.Column('quantity_delta', sa.Integer(), nullable=False),
        sa.Column('stock_before', sa.Integer(), nullable=False),
        sa.Column('stock_after', sa.Integer(), nullable=False),
        sa.Column('unit_cost_mxn', sa.Integer(), nullable=True),
        sa.Column('batch_code', sa.String(length=100), nullable=True),
        sa.Column('supplier_id', sa.Integer(), nullable=True),
        sa.Column('actor_user_id', sa.Integer(), nullable=True),
        sa.Column('reference_number', sa.String(length=100), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('is_reconciled', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.ForeignKeyConstraint(['actor_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['supplier_id'], ['suppliers.id'], ),
        sa.ForeignKeyConstraint(['variant_id'], ['product_variants.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_inventory_movements_variant_id'), 'inventory_movements', ['variant_id'], unique=False)
    op.create_index(op.f('ix_inventory_movements_movement_type'), 'inventory_movements', ['movement_type'], unique=False)
    op.create_index(op.f('ix_inventory_movements_batch_code'), 'inventory_movements', ['batch_code'], unique=False)
    op.create_index(op.f('ix_inventory_movements_supplier_id'), 'inventory_movements', ['supplier_id'], unique=False)
    op.create_index(op.f('ix_inventory_movements_actor_user_id'), 'inventory_movements', ['actor_user_id'], unique=False)
    op.create_index(op.f('ix_inventory_movements_created_at'), 'inventory_movements', ['created_at'], unique=False)
    op.create_index('ix_inventory_movements_variant_created', 'inventory_movements', ['variant_id', 'created_at'], unique=False)
    op.create_index('ix_inventory_movements_supplier_created', 'inventory_movements', ['supplier_id', 'created_at'], unique=False)
    op.create_index('ix_inventory_movements_actor_created', 'inventory_movements', ['actor_user_id', 'created_at'], unique=False)

    # Add new columns to product_variants table (use batch mode for SQLite compatibility)
    with op.batch_alter_table('product_variants') as batch_op:
        batch_op.add_column(sa.Column('supplier_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('unit_cost_mxn', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('batch_code', sa.String(length=100), nullable=True))
        batch_op.create_index(op.f('ix_product_variants_supplier_id'), ['supplier_id'])
        batch_op.create_index(op.f('ix_product_variants_batch_code'), ['batch_code'])
        batch_op.create_foreign_key('fk_product_variants_supplier_id_suppliers', 'suppliers', ['supplier_id'], ['id'])


def downgrade() -> None:
    # Remove columns from product_variants (use batch mode for SQLite compatibility)
    with op.batch_alter_table('product_variants') as batch_op:
        batch_op.drop_constraint('fk_product_variants_supplier_id_suppliers', type_='foreignkey')
        batch_op.drop_index(op.f('ix_product_variants_batch_code'))
        batch_op.drop_index(op.f('ix_product_variants_supplier_id'))
        batch_op.drop_column('batch_code')
        batch_op.drop_column('unit_cost_mxn')
        batch_op.drop_column('supplier_id')

    # Drop inventory_movements table
    op.drop_index('ix_inventory_movements_actor_created', table_name='inventory_movements')
    op.drop_index('ix_inventory_movements_supplier_created', table_name='inventory_movements')
    op.drop_index('ix_inventory_movements_variant_created', table_name='inventory_movements')
    op.drop_index(op.f('ix_inventory_movements_created_at'), table_name='inventory_movements')
    op.drop_index(op.f('ix_inventory_movements_actor_user_id'), table_name='inventory_movements')
    op.drop_index(op.f('ix_inventory_movements_supplier_id'), table_name='inventory_movements')
    op.drop_index(op.f('ix_inventory_movements_batch_code'), table_name='inventory_movements')
    op.drop_index(op.f('ix_inventory_movements_movement_type'), table_name='inventory_movements')
    op.drop_index(op.f('ix_inventory_movements_variant_id'), table_name='inventory_movements')
    op.drop_table('inventory_movements')

    # Drop suppliers table
    op.drop_index(op.f('ix_suppliers_is_active'), table_name='suppliers')
    op.drop_index(op.f('ix_suppliers_slug'), table_name='suppliers')
    op.drop_index(op.f('ix_suppliers_name'), table_name='suppliers')
    op.drop_table('suppliers')

    # Drop users table
    op.drop_index(op.f('ix_users_role'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')