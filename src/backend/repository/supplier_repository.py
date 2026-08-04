from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.supplier import Supplier


class ISupplierRepository(ABC):
    @abstractmethod
    async def create(self, supplier: Supplier) -> Supplier:
        pass

    @abstractmethod
    async def get_by_id(self, supplier_id: UUID) -> Optional[Supplier]:
        pass

    @abstractmethod
    async def get_all(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[Supplier]:
        pass

    @abstractmethod
    async def update(self, supplier: Supplier) -> Supplier:
        pass

    @abstractmethod
    async def delete(self, supplier: Supplier) -> None:
        pass


class SupplierRepository(ISupplierRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, supplier: Supplier) -> Supplier:
        self._session.add(supplier)
        return supplier

    async def get_by_id(self, supplier_id: UUID) -> Optional[Supplier]:
        statement = select(Supplier).where(Supplier.id == supplier_id)
        result = await self._session.execute(statement)
        return result.scalar_one_or_none()

    async def get_all(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[Supplier]:
        statement = select(Supplier).order_by(Supplier.name)
        if offset:
            statement = statement.offset(offset)
        if limit:
            statement = statement.limit(limit)
        result = await self._session.execute(statement)
        return list(result.scalars())

    async def update(self, supplier: Supplier) -> Supplier:
        return supplier

    async def delete(self, supplier: Supplier) -> None:
        await self._session.delete(supplier)
