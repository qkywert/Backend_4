from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.client import Client


class IClientRepository(ABC):
    @abstractmethod
    async def create(self, client: Client) -> Client:
        pass

    @abstractmethod
    async def get_by_id(self, client_id: UUID) -> Optional[Client]:
        pass

    @abstractmethod
    async def get_all(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[Client]:
        pass

    @abstractmethod
    async def find_by_name(
        self, name: Optional[str] = None, surname: Optional[str] = None
    ) -> List[Client]:
        pass

    @abstractmethod
    async def update(self, client: Client) -> Client:
        pass

    @abstractmethod
    async def delete(self, client: Client) -> None:
        pass


class ClientRepository(IClientRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, client: Client) -> Client:
        self._session.add(client)
        return client

    async def get_by_id(self, client_id: UUID) -> Optional[Client]:
        statement = select(Client).where(Client.id == client_id)
        result = await self._session.execute(statement)
        return result.scalar_one_or_none()

    async def get_all(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[Client]:
        statement = select(Client).order_by(Client.registration_date.desc())
        if offset:
            statement = statement.offset(offset)
        if limit:
            statement = statement.limit(limit)
        result = await self._session.execute(statement)
        return list(result.scalars())

    async def find_by_name(
        self, name: Optional[str] = None, surname: Optional[str] = None
    ) -> List[Client]:
        statement = select(Client).order_by(Client.registration_date.desc())
        if name:
            statement = statement.where(Client.client_name.ilike(f"%{name}%"))
        if surname:
            statement = statement.where(Client.client_surname.ilike(f"%{surname}%"))
        result = await self._session.execute(statement)
        return list(result.scalars())

    async def update(self, client: Client) -> Client:
        return client

    async def delete(self, client: Client) -> None:
        await self._session.delete(client)
