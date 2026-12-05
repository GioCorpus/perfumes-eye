with open(
    "c:\\Users\\HP\\Documents\\Documentos Personales GACB\\Demo\\perfumes-eye\\backend\\migrations\\versions\\b030ef99de53_m6_add_orders_payments_webhooks.py",
    "a",
    encoding="utf-8",
) as f:
    f.write("    op.create_table('payments',\n")
    f.write("    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),\n")
    f.write("    sa.Column('order_id', sa.Integer(), nullable=False),\n")
    f.write(
        "    sa.Column('provider', sa.Enum('MERCADO_PAGO', 'CONEKTA', 'SANDBOX', name='paymentprovider'), nullable=False),\n"
    )
    f.write("    sa.Column('external_payment_id', sa.String(length=100), nullable=True),\n")
    f.write("    sa.Column('external_checkout_url', sa.String(length=500), nullable=True),\n")
    f.write("    sa.Column('external_checkout_expires_at', sa.String(length=30), nullable=True),\n")
    f.write("    sa.Column('amount_mxn', sa.Integer(), nullable=False),\n")
    f.write("    sa.Column('currency', sa.String(length=3), nullable=False),\n")
    f.write(
        "    sa.Column('status', sa.Enum('PENDING', 'SUCCEEDED', 'FAILED', 'CANCELLED', 'REFUNDED', name='paymentstatus'), nullable=False),\n"
    )
    f.write("    sa.Column('last_webhook_event_id', sa.String(length=100), nullable=True),\n")
    f.write("    sa.Column('last_webhook_at', sa.String(length=30), nullable=True),\n")
    f.write("    sa.Column('payment_method', sa.String(length=50), nullable=True),\n")
    f.write("    sa.Column('failure_reason', sa.Text(), nullable=True),\n")
    f.write("    sa.Column('metadata_json', sa.Text(), nullable=True),\n")
    f.write("    sa.Column('created_at', sa.String(length=30), nullable=False),\n")
    f.write("    sa.Column('updated_at', sa.String(length=30), nullable=False),\n")
    f.write("    sa.Column('confirmed_at', sa.String(length=30), nullable=True),\n")
    f.write("    sa.ForeignKeyConstraint(['order_id'], ['orders.id'], ondelete='CASCADE'),\n")
    f.write("    sa.PrimaryKeyConstraint('id')\n")
    f.write("    )\n")
    f.write(
        "    op.create_index(op.f('ix_payments_external_payment_id'), 'payments', ['external_payment_id'], unique=False)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_payments_order_id'), 'payments', ['order_id'], unique=True)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_payments_provider'), 'payments', ['provider'], unique=False)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_payments_status'), 'payments', ['status'], unique=False)\n"
    )

print("Part 2a written successfully")
