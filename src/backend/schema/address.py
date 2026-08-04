from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class AddressBase(BaseModel):
    country: str = Field(..., min_length=1, max_length=100, description="Страна")
    city: str = Field(..., min_length=1, max_length=100, description="Город")
    street: str = Field(..., min_length=1, max_length=150, description="Улица и дом")


class AddressCreate(AddressBase):
    pass


class AddressUpdate(BaseModel):
    country: Optional[str] = Field(None, min_length=1, max_length=100)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    street: Optional[str] = Field(None, min_length=1, max_length=150)


class AddressResponse(AddressBase):
    id: UUID

    class Config:
        from_attributes = True
