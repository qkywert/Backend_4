from datetime import date
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ClientBase(BaseModel):
    client_name: str = Field(
        ..., min_length=1, max_length=100, description="Имя клиента"
    )
    client_surname: str = Field(
        ..., min_length=1, max_length=100, description="Фамилия клиента"
    )
    birthday: date = Field(..., description="Дата рождения клиента")
    gender: str = Field(..., min_length=1, max_length=20, description="Пол клиента")
    address_id: UUID = Field(..., description="Идентификатор адреса клиента")


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    client_name: Optional[str] = Field(None, min_length=1, max_length=100)
    client_surname: Optional[str] = Field(None, min_length=1, max_length=100)
    birthday: Optional[date] = None
    gender: Optional[str] = Field(None, min_length=1, max_length=20)
    address_id: Optional[UUID] = None


class ClientResponse(ClientBase):
    id: UUID
    registration_date: date

    class Config:
        from_attributes = True
