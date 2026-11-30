with open(
    "c:\\Users\\HP\\Documents\\Documentos Personales GACB\\Demo\\perfumes-eye\\backend\\migrations\\versions\\b030ef99de53_m6_add_orders_payments_webhooks.py",
    "a",
    encoding="utf-8",
) as f:
    f.write("    op.create_table('payment_webhook_events',\n")
    f.write("    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),\n")
    f.write(
        "    sa.Column('provider', sa.Enum('MERCADO_PAGO', 'CONEKTA', 'SANDBOX', name='paymentprovider'), nullable=False),\n"
    )
    f.write("    sa.Column('external_event_id', sa.String(length=100), nullable=False),\n")
    f.write("    sa.Column('event_type', sa.String(length=50), nullable=False),\n")
    f.write("    sa.Column('payload_json', sa.Text(), nullable=False),\n")
    f.write("    sa.Column('processed', sa.Boolean(), nullable=False),\n")
    f.write("    sa.Column('processed_at', sa.String(length=30), nullable=True),\n")
    f.write("    sa.Column('error_message', sa.Text(), nullable=True),\n")
    f.write("    sa.Column('payment_id', sa.Integer(), nullable=True),\n")
    f.write("    sa.Column('received_at', sa.String(length=30), nullable=False),\n")
    f.write("    sa.ForeignKeyConstraint(['payment_id'], ['payments.id'], ),\n")
    f.write("    sa.PrimaryKeyConstraint('id'),\n")
    f.write(
        "    sa.UniqueConstraint('provider', 'external_event_id', name='uq_webhook_provider_event')\n"
    )
    f.write("    )\n")
    f.write(
        "    op.create_index(op.f('ix_payment_webhook_events_external_event_id'), 'payment_webhook_events', ['external_event_id'], unique=False)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_payment_webhook_events_payment_id'), 'payment_webhook_events', ['payment_id'], unique=False)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_payment_webhook_events_provider'), 'payment_webhook_events', ['provider'], unique=False)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_payment_webhook_events_received_at'), 'payment_webhook_events', ['received_at'], unique=False)\n"
    )
    f.write(
        "    op.create_index('ix_webhook_provider_received', 'payment_webhook_events', ['provider', 'received_at'], unique=False)\n"
    )

print("Part 3 written successfully")
