from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SupplierBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    slug: str = Field(..., min_length=1, max_length=220)
    contact_name: str | None = Field(None, max_length=200)
    contact_email: EmailStr | None = None
    contact_phone: str | None = Field(None, max_length=50)
    address: str | None = None
    tax_id: str | None = Field(None, max_length=50)
    payment_terms: str | None = Field(None, max_length=100)
    currency: str = Field(default="MXN", max_length=3)
    is_active: bool = True
    is_preferred: bool = False
    notes: str | None = None


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    slug: str | None = Field(None, min_length=1, max_length=220)
    contact_name: str | None = Field(None, max_length=200)
    contact_email: EmailStr | None = None
    contact_phone: str | None = Field(None, max_length=50)
    address: str | None = None
    tax_id: str | None = Field(None, max_length=50)
    payment_terms: str | None = Field(None, max_length=100)
    currency: str | None = Field(None, max_length=3)
    is_active: bool | None = None
    is_preferred: bool | None = None
    notes: str | None = None


class SupplierRead(SupplierBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SupplierList(BaseModel):
    items: list[SupplierRead]
    total: int
    page: int
    page_size: int
    total_pages: int
