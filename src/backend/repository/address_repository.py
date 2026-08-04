from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.address import Address


class IAddressRepository(ABC):
    @abstractmethod
    async def create(self, address: Address) -> Address:
        pass

    @abstractmethod
    async def get_by_id(self, address_id: UUID) -> Optional[Address]:
        pass

    @abstractmethod
    async def update(self, address: Address) -> Address:
        pass

    @abstractmethod
    async def delete(self, address: Address) -> None:
        pass


class AddressRepository(IAddressRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, address: Address) -> Address:
        self._session.add(address)
        return address

    async def get_by_id(self, address_id: UUID) -> Optional[Address]:
        statement = select(Address).where(Address.id == address_id)
        result = await self._session.execute(statement)
        return result.scalar_one_or_none()

    async def update(self, address: Address) -> Address:
        return address

    async def delete(self, address: Address) -> None:
        await self._session.delete(address)
