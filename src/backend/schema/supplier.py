from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class SupplierBase(BaseModel):
    name: str = Field(
        ..., min_length=1, max_length=100, description="Название поставщика"
    )
    phone_number: str = Field(
        ..., min_length=1, max_length=30, description="Телефон поставщика"
    )
    address_id: UUID = Field(..., description="ID адреса поставщика")


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone_number: Optional[str] = Field(None, min_length=1, max_length=30)
    address_id: Optional[UUID] = None


class SupplierResponse(SupplierBase):
    id: UUID

    class Config:
        from_attributes = True
