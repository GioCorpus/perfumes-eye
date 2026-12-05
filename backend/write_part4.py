with open(
    "c:\\Users\\HP\\Documents\\Documentos Personales GACB\\Demo\\perfumes-eye\\backend\\migrations\\versions\\b030ef99de53_m6_add_orders_payments_webhooks.py",
    "a",
    encoding="utf-8",
) as f:
    f.write("    op.create_table('order_items',\n")
    f.write("    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),\n")
    f.write("    sa.Column('order_id', sa.Integer(), nullable=False),\n")
    f.write("    sa.Column('variant_id', sa.Integer(), nullable=False),\n")
    f.write("    sa.Column('quantity', sa.Integer(), nullable=False),\n")
    f.write("    sa.Column('unit_price_mxn', sa.Integer(), nullable=False),\n")
    f.write("    sa.Column('line_total_mxn', sa.Integer(), nullable=False),\n")
    f.write("    sa.Column('inventory_source', sa.String(length=20), nullable=False),\n")
    f.write("    sa.Column('lead_time_days', sa.Integer(), nullable=True),\n")
    f.write("    sa.Column('supplier_id', sa.Integer(), nullable=True),\n")
    f.write("    sa.Column('unit_cost_mxn', sa.Integer(), nullable=True),\n")
    f.write("    sa.Column('batch_code', sa.String(length=100), nullable=True),\n")
    f.write("    sa.Column('created_at', sa.String(length=30), nullable=False),\n")
    f.write("    sa.Column('updated_at', sa.String(length=30), nullable=False),\n")
    f.write("    sa.ForeignKeyConstraint(['order_id'], ['orders.id'], ondelete='CASCADE'),\n")
    f.write("    sa.ForeignKeyConstraint(['supplier_id'], ['suppliers.id'], ),\n")
    f.write(
        "    sa.ForeignKeyConstraint(['variant_id'], ['product_variants.id'], ondelete='CASCADE'),\n"
    )
    f.write("    sa.PrimaryKeyConstraint('id'),\n")
    f.write("    sa.UniqueConstraint('order_id', 'variant_id', name='uq_order_variant')\n")
    f.write("    )\n")
    f.write(
        "    op.create_index(op.f('ix_order_items_batch_code'), 'order_items', ['batch_code'], unique=False)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_order_items_order_id'), 'order_items', ['order_id'], unique=False)\n"
    )
    f.write(
        "    op.create_index('ix_order_items_order_variant', 'order_items', ['order_id', 'variant_id'], unique=False)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_order_items_supplier_id'), 'order_items', ['supplier_id'], unique=False)\n"
    )
    f.write(
        "    op.create_index(op.f('ix_order_items_variant_id'), 'order_items', ['variant_id'], unique=False)\n"
    )
    f.write("    # ### end Alembic commands ###\n\n\n")

print("Part 4 written successfully")
