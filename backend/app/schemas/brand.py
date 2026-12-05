from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BrandBase(BaseModel):
    name: str
    slug: str
    description: str | None = None
    origin_type: str  # ARABIAN, DESIGNER
    logo_url: str | None = None
    website_url: str | None = None


class BrandCreate(BrandBase):
    pass


class BrandUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    description: str | None = None
    origin_type: str | None = None
    logo_url: str | None = None
    website_url: str | None = None
    is_active: bool | None = None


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
