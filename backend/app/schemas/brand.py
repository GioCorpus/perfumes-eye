from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class BrandBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    origin_type: str  # ARABIAN, DESIGNER
    logo_url: Optional[str] = None
    website_url: Optional[str] = None


class BrandCreate(BrandBase):
    pass


class BrandUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    origin_type: Optional[str] = None
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    is_active: Optional[bool] = None


class BrandRead(BrandBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BrandList(BaseModel):
    items: list[BrandRead]
    total: int
    page: int
    page_size: int
    total_pages: int
