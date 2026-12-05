from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.product import InventorySource


# --- Product Image ---
class ProductImageRead(BaseModel):
    id: int
    product_id: int
    url: str
    alt_text: str | None = None
    display_order: int
    is_primary: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductImageCreate(BaseModel):
    url: str = Field(..., max_length=500)
    alt_text: str | None = Field(None, max_length=200)
    display_order: int = 0
    is_primary: bool = False


class ProductImageUpdate(BaseModel):
    url: str | None = Field(None, max_length=500)
    alt_text: str | None = Field(None, max_length=200)
    display_order: int | None = None
    is_primary: bool | None = None


# --- Product Variant ---
class ProductVariantRead(BaseModel):
    id: int
    product_id: int
    sku: str
    name: str
    size_ml: int | None = None
    is_tester: bool
    price_mxn: int
    compare_at_price_mxn: int | None = None
    inventory_source: InventorySource
    stock_on_hand: int
    lead_time_days: int | None = None
    is_active: bool
    is_default: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class ProductVariantCreate(BaseModel):
    sku: str = Field(..., min_length=1, max_length=60)
    name: str = Field(..., min_length=1, max_length=100)
    size_ml: int | None = Field(None, ge=1, le=10000)
    is_tester: bool = False
    price_mxn: int = Field(..., ge=0)
    compare_at_price_mxn: int | None = Field(None, ge=0)
    inventory_source: InventorySource = InventorySource.OWN_STOCK
    stock_on_hand: int = Field(default=0, ge=0)
    lead_time_days: int | None = Field(None, ge=0)
    supplier_id: int | None = None
    unit_cost_mxn: int | None = Field(None, ge=0)
    batch_code: str | None = Field(None, max_length=100)
    is_active: bool = True
    is_default: bool = False


class ProductVariantUpdate(BaseModel):
    sku: str | None = Field(None, min_length=1, max_length=60)
    name: str | None = Field(None, min_length=1, max_length=100)
    size_ml: int | None = Field(None, ge=1, le=10000)
    is_tester: bool | None = None
    price_mxn: int | None = Field(None, ge=0)
    compare_at_price_mxn: int | None = Field(None, ge=0)
    inventory_source: InventorySource | None = None
    stock_on_hand: int | None = Field(None, ge=0)
    lead_time_days: int | None = Field(None, ge=0)
    supplier_id: int | None = None
    unit_cost_mxn: int | None = Field(None, ge=0)
    batch_code: str | None = Field(None, max_length=100)
    is_active: bool | None = None
    is_default: bool | None = None


# --- Product (list/summary) ---
class ProductRead(BaseModel):
    id: int
    name: str
    slug: str
    short_description: str | None = None
    brand_id: int
    brand_name: str
    brand_slug: str
    brand_origin_type: str
    category_id: int | None = None
    category_name: str | None = None
    category_slug: str | None = None
    gender: str
    olfactory_family: str | None = None
    concentration: str | None = None
    is_active: bool
    is_featured: bool
    is_new_arrival: bool
    created_at: datetime
    updated_at: datetime

    # Computed fields
    min_price_mxn: int
    max_price_mxn: int
    has_discount: bool
    default_variant: ProductVariantRead | None = None
    primary_image_url: str | None = None

    model_config = ConfigDict(from_attributes=True)


# --- Product Detail (full) ---
class ProductDetail(ProductRead):
    description: str | None = None
    top_notes: str | None = None
    heart_notes: str | None = None
    base_notes: str | None = None
    meta_title: str | None = None
    meta_description: str | None = None
    variants: list[ProductVariantRead] = []
    images: list[ProductImageRead] = []


# --- Product List Response ---
class ProductList(BaseModel):
    items: list[ProductRead]
    total: int
    page: int
    page_size: int
    total_pages: int


# --- Filter Parameters ---
class ProductFilterParams(BaseModel):
    q: str | None = Field(None, description="Search query (name, description)")
    origin_type: Literal["ARABIAN", "DESIGNER"] | None = None
    brand: str | None = Field(None, description="Brand slug")
    category: str | None = Field(None, description="Category slug")
    gender: Literal["MEN", "WOMEN", "UNISEX"] | None = None
    olfactory_family: str | None = None
    inventory_source: Literal["OWN_STOCK", "SUPPLIER_STOCK", "MADE_TO_ORDER"] | None = None
    min_price: int | None = Field(None, description="Min price in MXN cents")
    max_price: int | None = Field(None, description="Max price in MXN cents")
    is_featured: bool | None = None
    is_new_arrival: bool | None = None


# --- Sort Parameters ---
class ProductSortParams(BaseModel):
    sort: Literal["featured", "price_asc", "price_desc", "newest", "name_asc", "name_desc"] = (
        "featured"
    )


# --- Admin Product Create/Update ---
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    slug: str = Field(..., min_length=1, max_length=220)
    description: str | None = None
    short_description: str | None = None
    brand_id: int
    category_id: int | None = None
    gender: str = Field(..., pattern="^(MEN|WOMEN|UNISEX)$")
    olfactory_family: str | None = Field(None, max_length=50)
    concentration: str | None = Field(None, max_length=30)
    top_notes: str | None = None
    heart_notes: str | None = None
    base_notes: str | None = None
    meta_title: str | None = Field(None, max_length=200)
    meta_description: str | None = Field(None, max_length=300)
    is_active: bool = True
    is_featured: bool = False
    is_new_arrival: bool = False


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    slug: str | None = Field(None, min_length=1, max_length=220)
    description: str | None = None
    short_description: str | None = None
    brand_id: int | None = None
    category_id: int | None = None
    gender: str | None = Field(None, pattern="^(MEN|WOMEN|UNISEX)$")
    olfactory_family: str | None = Field(None, max_length=50)
    concentration: str | None = Field(None, max_length=30)
    top_notes: str | None = None
    heart_notes: str | None = None
    base_notes: str | None = None
    meta_title: str | None = Field(None, max_length=200)
    meta_description: str | None = Field(None, max_length=300)
    is_active: bool | None = None
    is_featured: bool | None = None
    is_new_arrival: bool | None = None
