from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.product import InventorySource


# --- Product Image ---
class ProductImageRead(BaseModel):
    id: int
    product_id: int
    url: str
    alt_text: Optional[str] = None
    display_order: int
    is_primary: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductImageCreate(BaseModel):
    url: str = Field(..., max_length=500)
    alt_text: Optional[str] = Field(None, max_length=200)
    display_order: int = 0
    is_primary: bool = False


class ProductImageUpdate(BaseModel):
    url: Optional[str] = Field(None, max_length=500)
    alt_text: Optional[str] = Field(None, max_length=200)
    display_order: Optional[int] = None
    is_primary: Optional[bool] = None


# --- Product Variant ---
class ProductVariantRead(BaseModel):
    id: int
    product_id: int
    sku: str
    name: str
    size_ml: Optional[int] = None
    is_tester: bool
    price_mxn: int
    compare_at_price_mxn: Optional[int] = None
    inventory_source: InventorySource
    stock_on_hand: int
    lead_time_days: Optional[int] = None
    is_active: bool
    is_default: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class ProductVariantCreate(BaseModel):
    sku: str = Field(..., min_length=1, max_length=60)
    name: str = Field(..., min_length=1, max_length=100)
    size_ml: Optional[int] = Field(None, ge=1, le=10000)
    is_tester: bool = False
    price_mxn: int = Field(..., ge=0)
    compare_at_price_mxn: Optional[int] = Field(None, ge=0)
    inventory_source: InventorySource = InventorySource.OWN_STOCK
    stock_on_hand: int = Field(default=0, ge=0)
    lead_time_days: Optional[int] = Field(None, ge=0)
    supplier_id: Optional[int] = None
    unit_cost_mxn: Optional[int] = Field(None, ge=0)
    batch_code: Optional[str] = Field(None, max_length=100)
    is_active: bool = True
    is_default: bool = False


class ProductVariantUpdate(BaseModel):
    sku: Optional[str] = Field(None, min_length=1, max_length=60)
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    size_ml: Optional[int] = Field(None, ge=1, le=10000)
    is_tester: Optional[bool] = None
    price_mxn: Optional[int] = Field(None, ge=0)
    compare_at_price_mxn: Optional[int] = Field(None, ge=0)
    inventory_source: Optional[InventorySource] = None
    stock_on_hand: Optional[int] = Field(None, ge=0)
    lead_time_days: Optional[int] = Field(None, ge=0)
    supplier_id: Optional[int] = None
    unit_cost_mxn: Optional[int] = Field(None, ge=0)
    batch_code: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None


# --- Product (list/summary) ---
class ProductRead(BaseModel):
    id: int
    name: str
    slug: str
    short_description: Optional[str] = None
    brand_id: int
    brand_name: str
    brand_slug: str
    brand_origin_type: str
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    category_slug: Optional[str] = None
    gender: str
    olfactory_family: Optional[str] = None
    concentration: Optional[str] = None
    is_active: bool
    is_featured: bool
    is_new_arrival: bool
    created_at: datetime
    updated_at: datetime

    # Computed fields
    min_price_mxn: int
    max_price_mxn: int
    has_discount: bool
    default_variant: Optional[ProductVariantRead] = None
    primary_image_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# --- Product Detail (full) ---
class ProductDetail(ProductRead):
    description: Optional[str] = None
    top_notes: Optional[str] = None
    heart_notes: Optional[str] = None
    base_notes: Optional[str] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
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
    q: Optional[str] = Field(None, description="Search query (name, description)")
    origin_type: Optional[Literal["ARABIAN", "DESIGNER"]] = None
    brand: Optional[str] = Field(None, description="Brand slug")
    category: Optional[str] = Field(None, description="Category slug")
    gender: Optional[Literal["MEN", "WOMEN", "UNISEX"]] = None
    olfactory_family: Optional[str] = None
    inventory_source: Optional[Literal["OWN_STOCK", "SUPPLIER_STOCK", "MADE_TO_ORDER"]] = None
    min_price: Optional[int] = Field(None, description="Min price in MXN cents")
    max_price: Optional[int] = Field(None, description="Max price in MXN cents")
    is_featured: Optional[bool] = None
    is_new_arrival: Optional[bool] = None


# --- Sort Parameters ---
class ProductSortParams(BaseModel):
    sort: Literal["featured", "price_asc", "price_desc", "newest", "name_asc", "name_desc"] = (
        "featured"
    )


# --- Admin Product Create/Update ---
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    slug: str = Field(..., min_length=1, max_length=220)
    description: Optional[str] = None
    short_description: Optional[str] = None
    brand_id: int
    category_id: Optional[int] = None
    gender: str = Field(..., pattern="^(MEN|WOMEN|UNISEX)$")
    olfactory_family: Optional[str] = Field(None, max_length=50)
    concentration: Optional[str] = Field(None, max_length=30)
    top_notes: Optional[str] = None
    heart_notes: Optional[str] = None
    base_notes: Optional[str] = None
    meta_title: Optional[str] = Field(None, max_length=200)
    meta_description: Optional[str] = Field(None, max_length=300)
    is_active: bool = True
    is_featured: bool = False
    is_new_arrival: bool = False


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    slug: Optional[str] = Field(None, min_length=1, max_length=220)
    description: Optional[str] = None
    short_description: Optional[str] = None
    brand_id: Optional[int] = None
    category_id: Optional[int] = None
    gender: Optional[str] = Field(None, pattern="^(MEN|WOMEN|UNISEX)$")
    olfactory_family: Optional[str] = Field(None, max_length=50)
    concentration: Optional[str] = Field(None, max_length=30)
    top_notes: Optional[str] = None
    heart_notes: Optional[str] = None
    base_notes: Optional[str] = None
    meta_title: Optional[str] = Field(None, max_length=200)
    meta_description: Optional[str] = Field(None, max_length=300)
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None
    is_new_arrival: Optional[bool] = None
