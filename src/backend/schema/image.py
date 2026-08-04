from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ImageCreate(BaseModel):
    product_id: UUID = Field(
        ..., description="ID товара к которому относится изображение"
    )


class ImageUpdate(BaseModel):
    product_id: Optional[UUID] = Field(None, description="Новый ID товара")


class ImageResponse(BaseModel):
    id: UUID
    product_id: Optional[UUID] = Field(
        None, description="ID товара, к которому привязано изображение"
    )

    class Config:
        from_attributes = True
