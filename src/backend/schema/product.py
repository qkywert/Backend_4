from datetime import date
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Название товара")
    category: str = Field(..., min_length=1, max_length=100, description="Категория")
    price: float = Field(..., gt=0, description="Цена товара")
    available_stock: int = Field(..., ge=0, description="Количество товара на складе")
    last_update_date: date = Field(..., description="Дата последней закупки")
    supplier_id: UUID = Field(..., description="ID поставщика")
    image_id: Optional[UUID] = Field(None, description="ID изображения товара")


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    price: Optional[float] = Field(None, gt=0)
    available_stock: Optional[int] = Field(None, ge=0)
    last_update_date: Optional[date] = None
    supplier_id: Optional[UUID] = None
    image_id: Optional[UUID] = None


class ProductDecrease(BaseModel):
    decrease_by: int = Field(..., gt=0, description="На сколько уменьшить количество")


class ProductResponse(ProductBase):
    id: UUID

    class Config:
        from_attributes = True
