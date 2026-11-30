"""M3_create_catalog_models

Revision ID: 9fcf017eb251
Revises: 
Create Date: 2026-11-29 14:42:39.395622

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9fcf017eb251'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create brands table
    op.create_table(
        'brands',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('slug', sa.String(length=120), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('origin_type', sa.String(length=20), nullable=False),
        sa.Column('logo_url', sa.String(length=500), nullable=True),
        sa.Column('website_url', sa.String(length=500), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.Column('updated_at', sa.String(length=30), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        sa.UniqueConstraint('slug'),
    )
    op.create_index(op.f('ix_brands_name'), 'brands', ['name'], unique=False)
    op.create_index(op.f('ix_brands_slug'), 'brands', ['slug'], unique=False)
    op.create_index(op.f('ix_brands_origin_type'), 'brands', ['origin_type'], unique=False)
    
    # Create categories table
    op.create_table(
        'categories',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('slug', sa.String(length=120), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('parent_id', sa.Integer(), nullable=True),
        sa.Column('gender', sa.String(length=20), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('display_order', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.Column('updated_at', sa.String(length=30), nullable=False),
        sa.ForeignKeyConstraint(['parent_id'], ['categories.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        sa.UniqueConstraint('slug'),
    )
    op.create_index(op.f('ix_categories_name'), 'categories', ['name'], unique=False)
    op.create_index(op.f('ix_categories_slug'), 'categories', ['slug'], unique=False)
    op.create_index(op.f('ix_categories_parent_id'), 'categories', ['parent_id'], unique=False)
    op.create_index(op.f('ix_categories_gender'), 'categories', ['gender'], unique=False)
    
    # Create products table
    op.create_table(
        'products',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('slug', sa.String(length=220), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('short_description', sa.Text(), nullable=True),
        sa.Column('brand_id', sa.Integer(), nullable=False),
        sa.Column('category_id', sa.Integer(), nullable=True),
        sa.Column('gender', sa.String(length=20), nullable=False),
        sa.Column('olfactory_family', sa.String(length=50), nullable=True),
        sa.Column('concentration', sa.String(length=30), nullable=True),
        sa.Column('top_notes', sa.Text(), nullable=True),
        sa.Column('heart_notes', sa.Text(), nullable=True),
        sa.Column('base_notes', sa.Text(), nullable=True),
        sa.Column('meta_title', sa.String(length=200), nullable=True),
        sa.Column('meta_description', sa.String(length=300), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('is_featured', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('is_new_arrival', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.Column('updated_at', sa.String(length=30), nullable=False),
        sa.ForeignKeyConstraint(['brand_id'], ['brands.id'], ),
        sa.ForeignKeyConstraint(['category_id'], ['categories.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('slug'),
    )
    op.create_index(op.f('ix_products_name'), 'products', ['name'], unique=False)
    op.create_index(op.f('ix_products_slug'), 'products', ['slug'], unique=False)
    op.create_index(op.f('ix_products_brand_id'), 'products', ['brand_id'], unique=False)
    op.create_index(op.f('ix_products_category_id'), 'products', ['category_id'], unique=False)
    op.create_index(op.f('ix_products_gender'), 'products', ['gender'], unique=False)
    op.create_index(op.f('ix_products_olfactory_family'), 'products', ['olfactory_family'], unique=False)
    op.create_index(op.f('ix_products_is_featured'), 'products', ['is_featured'], unique=False)
    op.create_index(op.f('ix_products_is_new_arrival'), 'products', ['is_new_arrival'], unique=False)
    op.create_index('ix_products_brand_category', 'products', ['brand_id', 'category_id'], unique=False)
    op.create_index('ix_products_gender_family', 'products', ['gender', 'olfactory_family'], unique=False)
    op.create_index('ix_products_featured_new', 'products', ['is_featured', 'is_new_arrival'], unique=False)
    
    # Create product_variants table
    op.create_table(
        'product_variants',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('sku', sa.String(length=60), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('size_ml', sa.Integer(), nullable=True),
        sa.Column('is_tester', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('price_mxn', sa.Integer(), nullable=False),
        sa.Column('compare_at_price_mxn', sa.Integer(), nullable=True),
        sa.Column('inventory_source', sa.String(length=20), nullable=False),
        sa.Column('stock_on_hand', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('lead_time_days', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('is_default', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.Column('updated_at', sa.String(length=30), nullable=False),
        sa.ForeignKeyConstraint(['product_id'], ['products.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('sku'),
        sa.UniqueConstraint('product_id', 'name', name='uq_variant_product_name'),
    )
    op.create_index(op.f('ix_product_variants_sku'), 'product_variants', ['sku'], unique=False)
    op.create_index(op.f('ix_product_variants_product_id'), 'product_variants', ['product_id'], unique=False)
    op.create_index(op.f('ix_product_variants_inventory_source'), 'product_variants', ['inventory_source'], unique=False)
    op.create_index('ix_variants_product_active', 'product_variants', ['product_id', 'is_active'], unique=False)
    op.create_index('ix_variants_inventory_source', 'product_variants', ['inventory_source'], unique=False)
    
    # Create product_images table
    op.create_table(
        'product_images',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('url', sa.String(length=500), nullable=False),
        sa.Column('alt_text', sa.String(length=200), nullable=True),
        sa.Column('display_order', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('is_primary', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.ForeignKeyConstraint(['product_id'], ['products.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_product_images_product_id'), 'product_images', ['product_id'], unique=False)
    
    # Create inventories table
    op.create_table(
        'inventories',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('variant_id', sa.Integer(), nullable=False),
        sa.Column('stock_on_hand', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('reserved_quantity', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('available_quantity', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('reorder_point', sa.Integer(), nullable=False, server_default=sa.text('10')),
        sa.Column('reorder_quantity', sa.Integer(), nullable=False, server_default=sa.text('50')),
        sa.Column('supplier_sku', sa.String(length=100), nullable=True),
        sa.Column('supplier_lead_time_days', sa.Integer(), nullable=True),
        sa.Column('warehouse_location', sa.String(length=100), nullable=True),
        sa.Column('is_tracked', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('allow_backorder', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.String(length=30), nullable=False),
        sa.Column('updated_at', sa.String(length=30), nullable=False),
        sa.Column('last_counted_at', sa.String(length=30), nullable=True),
        sa.ForeignKeyConstraint(['variant_id'], ['product_variants.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('variant_id'),
    )
    op.create_index(op.f('ix_inventories_variant_id'), 'inventories', ['variant_id'], unique=False)
    op.create_index('ix_inventory_available', 'inventories', ['available_quantity'], unique=False)
    op.create_index('ix_inventory_reorder', 'inventories', ['reorder_point', 'stock_on_hand'], unique=False)
    # ### end Alembic commands ###


def downgrade() -> None:
    # ### commands auto generated by Alembic - please adjust! ###
    op.drop_index('ix_inventory_reorder', table_name='inventories')
    op.drop_index('ix_inventory_available', table_name='inventories')
    op.drop_index(op.f('ix_inventories_variant_id'), table_name='inventories')
    op.drop_table('inventories')
    
    op.drop_index(op.f('ix_product_images_product_id'), table_name='product_images')
    op.drop_table('product_images')
    
    op.drop_index('ix_variants_inventory_source', table_name='product_variants')
    op.drop_index('ix_variants_product_active', table_name='product_variants')
    op.drop_index(op.f('ix_product_variants_inventory_source'), table_name='product_variants')
    op.drop_index(op.f('ix_product_variants_product_id'), table_name='product_variants')
    op.drop_index(op.f('ix_product_variants_sku'), table_name='product_variants')
    op.drop_table('product_variants')
    
    op.drop_index('ix_products_featured_new', table_name='products')
    op.drop_index('ix_products_gender_family', table_name='products')
    op.drop_index('ix_products_brand_category', table_name='products')
    op.drop_index(op.f('ix_products_is_new_arrival'), table_name='products')
    op.drop_index(op.f('ix_products_is_featured'), table_name='products')
    op.drop_index(op.f('ix_products_olfactory_family'), table_name='products')
    op.drop_index(op.f('ix_products_gender'), table_name='products')
    op.drop_index(op.f('ix_products_category_id'), table_name='products')
    op.drop_index(op.f('ix_products_brand_id'), table_name='products')
    op.drop_index(op.f('ix_products_slug'), table_name='products')
    op.drop_index(op.f('ix_products_name'), table_name='products')
    op.drop_table('products')
    
    op.drop_index(op.f('ix_categories_gender'), table_name='categories')
    op.drop_index(op.f('ix_categories_parent_id'), table_name='categories')
    op.drop_index(op.f('ix_categories_slug'), table_name='categories')
    op.drop_index(op.f('ix_categories_name'), table_name='categories')
    op.drop_table('categories')
    
    op.drop_index(op.f('ix_brands_origin_type'), table_name='brands')
    op.drop_index(op.f('ix_brands_slug'), table_name='brands')
    op.drop_index(op.f('ix_brands_name'), table_name='brands')
    op.drop_table('brands')
    # ### end Alembic commands ###