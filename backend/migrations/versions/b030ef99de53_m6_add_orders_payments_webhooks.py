"""m6_add_orders_payments_webhooks

Revision ID: b030ef99de53
Revises: ab79588063bd_m5
Create Date: 2026-11-30T06:56:00.866518

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b030ef99de53'
down_revision: Union[str, None] = 'ab79588063bd_m5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create orders first (no FK to payments yet)
    op.create_table('orders',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('order_number', sa.String(length=30), nullable=False),
    sa.Column('access_token', sa.String(length=64), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=True),
    sa.Column('cart_id', sa.Integer(), nullable=True),
    sa.Column('status', sa.Enum('PENDING_PAYMENT', 'PAID', 'CANCELLED', 'REFUNDED', 'FULFILLED', name='orderstatus'), nullable=False),
    sa.Column('customer_email', sa.String(length=255), nullable=False),
    sa.Column('customer_phone', sa.String(length=30), nullable=True),
    sa.Column('customer_name', sa.String(length=200), nullable=False),
    sa.Column('shipping_address_line1', sa.String(length=200), nullable=False),
    sa.Column('shipping_address_line2', sa.String(length=200), nullable=True),
    sa.Column('shipping_city', sa.String(length=100), nullable=False),
    sa.Column('shipping_state', sa.String(length=100), nullable=False),
    sa.Column('shipping_postal_code', sa.String(length=10), nullable=False),
    sa.Column('shipping_country', sa.String(length=2), nullable=False),
    sa.Column('shipping_method', sa.String(length=50), nullable=True),
    sa.Column('shipping_carrier', sa.String(length=50), nullable=True),
    sa.Column('shipping_cost_mxn', sa.Integer(), nullable=False),
    sa.Column('shipping_lead_time_days', sa.Integer(), nullable=True),
    sa.Column('subtotal_mxn', sa.Integer(), nullable=False),
    sa.Column('shipping_mxn', sa.Integer(), nullable=False),
    sa.Column('tax_mxn', sa.Integer(), nullable=False),
    sa.Column('discount_mxn', sa.Integer(), nullable=False),
    sa.Column('total_mxn', sa.Integer(), nullable=False),
    sa.Column('payment_id', sa.Integer(), nullable=True),
    sa.Column('notes', sa.Text(), nullable=True),
    sa.Column('customer_notes', sa.Text(), nullable=True),
    sa.Column('created_at', sa.String(length=30), nullable=False),
    sa.Column('updated_at', sa.String(length=30), nullable=False),
    sa.Column('confirmed_at', sa.String(length=30), nullable=True),
    sa.Column('cancelled_at', sa.String(length=30), nullable=True),
    sa.ForeignKeyConstraint(['cart_id'], ['carts.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('payment_id')
    )
    op.create_index(op.f('ix_orders_access_token'), 'orders', ['access_token'], unique=True)
    op.create_index(op.f('ix_orders_cart_id'), 'orders', ['cart_id'], unique=False)
    op.create_index('ix_orders_created', 'orders', ['created_at'], unique=False)
    op.create_index(op.f('ix_orders_order_number'), 'orders', ['order_number'], unique=True)
    op.create_index(op.f('ix_orders_status'), 'orders', ['status'], unique=False)
    op.create_index(op.f('ix_orders_user_id'), 'orders', ['user_id'], unique=False)
    op.create_index('ix_orders_user_status', 'orders', ['user_id', 'status'], unique=False)
# Create payments (references orders - orders already exists)
    op.create_table('payments',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('order_id', sa.Integer(), nullable=False),
    sa.Column('provider', sa.Enum('MERCADO_PAGO', 'CONEKTA', 'SANDBOX', name='paymentprovider'), nullable=False),
    sa.Column('external_payment_id', sa.String(length=100), nullable=True),
    sa.Column('external_checkout_url', sa.String(length=500), nullable=True),
    sa.Column('external_checkout_expires_at', sa.String(length=30), nullable=True),
    sa.Column('amount_mxn', sa.Integer(), nullable=False),
    sa.Column('currency', sa.String(length=3), nullable=False),
    sa.Column('status', sa.Enum('PENDING', 'SUCCEEDED', 'FAILED', 'CANCELLED', 'REFUNDED', name='paymentstatus'), nullable=False),
    sa.Column('last_webhook_event_id', sa.String(length=100), nullable=True),
    sa.Column('last_webhook_at', sa.String(length=30), nullable=True),
    sa.Column('payment_method', sa.String(length=50), nullable=True),
    sa.Column('failure_reason', sa.Text(), nullable=True),
    sa.Column('metadata_json', sa.Text(), nullable=True),
    sa.Column('created_at', sa.String(length=30), nullable=False),
    sa.Column('updated_at', sa.String(length=30), nullable=False),
    sa.Column('confirmed_at', sa.String(length=30), nullable=True),
    sa.ForeignKeyConstraint(['order_id'], ['orders.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_payments_external_payment_id'), 'payments', ['external_payment_id'], unique=False)
    op.create_index(op.f('ix_payments_order_id'), 'payments', ['order_id'], unique=True)
    op.create_index(op.f('ix_payments_provider'), 'payments', ['provider'], unique=False)
    op.create_index(op.f('ix_payments_status'), 'payments', ['status'], unique=False)
    
    # Add FK from orders.payment_id to payments.id (now payments exists)
    op.create_foreign_key('fk_orders_payment_id', 'orders', 'payments', ['payment_id'], ['id'])
    
    # Create payment_webhook_events (references payments)
    op.create_table('payment_webhook_events',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('provider', sa.Enum('MERCADO_PAGO', 'CONEKTA', 'SANDBOX', name='paymentprovider'), nullable=False),
    sa.Column('external_event_id', sa.String(length=100), nullable=False),
    sa.Column('event_type', sa.String(length=50), nullable=False),
    sa.Column('payload_json', sa.Text(), nullable=False),
    sa.Column('processed', sa.Boolean(), nullable=False),
    sa.Column('processed_at', sa.String(length=30), nullable=True),
    sa.Column('error_message', sa.Text(), nullable=True),
    sa.Column('payment_id', sa.Integer(), nullable=True),
    sa.Column('received_at', sa.String(length=30), nullable=False),
    sa.ForeignKeyConstraint(['payment_id'], ['payments.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('provider', 'external_event_id', name='uq_webhook_provider_event')
    )
    op.create_index(op.f('ix_payment_webhook_events_external_event_id'), 'payment_webhook_events', ['external_event_id'], unique=False)
    op.create_index(op.f('ix_payment_webhook_events_payment_id'), 'payment_webhook_events', ['payment_id'], unique=False)
    op.create_index(op.f('ix_payment_webhook_events_provider'), 'payment_webhook_events', ['provider'], unique=False)
    op.create_index(op.f('ix_payment_webhook_events_received_at'), 'payment_webhook_events', ['received_at'], unique=False)
    op.create_index('ix_webhook_provider_received', 'payment_webhook_events', ['provider', 'received_at'], unique=False)
    
    # Create order_items (references orders, product_variants, suppliers)
    op.create_table('order_items',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('order_id', sa.Integer(), nullable=False),
    sa.Column('variant_id', sa.Integer(), nullable=False),
    sa.Column('quantity', sa.Integer(), nullable=False),
    sa.Column('unit_price_mxn', sa.Integer(), nullable=False),
    sa.Column('line_total_mxn', sa.Integer(), nullable=False),
    sa.Column('inventory_source', sa.String(length=20), nullable=False),
    sa.Column('lead_time_days', sa.Integer(), nullable=True),
    sa.Column('supplier_id', sa.Integer(), nullable=True),
    sa.Column('unit_cost_mxn', sa.Integer(), nullable=True),
    sa.Column('batch_code', sa.String(length=100), nullable=True),
    sa.Column('created_at', sa.String(length=30), nullable=False),
    sa.Column('updated_at', sa.String(length=30), nullable=False),
    sa.ForeignKeyConstraint(['order_id'], ['orders.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['supplier_id'], ['suppliers.id'], ),
    sa.ForeignKeyConstraint(['variant_id'], ['product_variants.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('order_id', 'variant_id', name='uq_order_variant')
    )
    op.create_index(op.f('ix_order_items_batch_code'), 'order_items', ['batch_code'], unique=False)
    op.create_index(op.f('ix_order_items_order_id'), 'order_items', ['order_id'], unique=False)
    op.create_index('ix_order_items_order_variant', 'order_items', ['order_id', 'variant_id'], unique=False)
    op.create_index(op.f('ix_order_items_supplier_id'), 'order_items', ['supplier_id'], unique=False)
    op.create_index(op.f('ix_order_items_variant_id'), 'order_items', ['variant_id'], unique=False)
def downgrade() -> None:
    op.drop_index(op.f('ix_order_items_variant_id'), table_name='order_items')
    op.drop_index(op.f('ix_order_items_supplier_id'), table_name='order_items')
    op.drop_index('ix_order_items_order_variant', table_name='order_items')
    op.drop_index(op.f('ix_order_items_order_id'), table_name='order_items')
    op.drop_index(op.f('ix_order_items_batch_code'), table_name='order_items')
    op.drop_table('order_items')
    op.drop_index('ix_webhook_provider_received', table_name='payment_webhook_events')
    op.drop_index(op.f('ix_payment_webhook_events_received_at'), table_name='payment_webhook_events')
    op.drop_index(op.f('ix_payment_webhook_events_provider'), table_name='payment_webhook_events')
    op.drop_index(op.f('ix_payment_webhook_events_payment_id'), table_name='payment_webhook_events')
    op.drop_index(op.f('ix_payment_webhook_events_external_event_id'), table_name='payment_webhook_events')
    op.drop_table('payment_webhook_events')
    op.drop_constraint('fk_orders_payment_id', 'orders', type_='foreignkey')
    op.drop_index(op.f('ix_payments_status'), table_name='payments')
    op.drop_index(op.f('ix_payments_provider'), table_name='payments')
    op.drop_index(op.f('ix_payments_order_id'), table_name='payments')
    op.drop_index(op.f('ix_payments_external_payment_id'), table_name='payments')
    op.drop_table('payments')
    op.drop_index('ix_orders_user_status', table_name='orders')
    op.drop_index(op.f('ix_orders_user_id'), table_name='orders')
    op.drop_index(op.f('ix_orders_status'), table_name='orders')
    op.drop_index(op.f('ix_orders_order_number'), table_name='orders')
    op.drop_index('ix_orders_created', table_name='orders')
    op.drop_index(op.f('ix_orders_cart_id'), table_name='orders')
    op.drop_index(op.f('ix_orders_access_token'), table_name='orders')
    op.drop_table('orders')
