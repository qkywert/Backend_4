from abc import ABC, abstractmethod
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from src.mapper.client_mapper import ClientMapper
from src.repository.client_repository import IClientRepository
from src.schema.address import AddressUpdate
from src.schema.client import ClientCreate, ClientResponse
from src.services.address_service import IAddressService


class IClientService(ABC):
    @abstractmethod
    async def create(self, dto: ClientCreate) -> ClientResponse:
        pass

    @abstractmethod
    async def get_by_id(self, client_id: UUID) -> Optional[ClientResponse]:
        pass

    @abstractmethod
    async def get_all(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[ClientResponse]:
        pass

    @abstractmethod
    async def find_by_name(
        self, name: Optional[str] = None, surname: Optional[str] = None
    ) -> List[ClientResponse]:
        pass

    @abstractmethod
    async def update_address(
        self, client_id: UUID, address_dto: AddressUpdate
    ) -> Optional[ClientResponse]:
        pass

    @abstractmethod
    async def delete(self, client_id: UUID) -> bool:
        pass


class ClientService(IClientService):
    def __init__(
        self,
        repository: IClientRepository,
        mapper: ClientMapper,
        address_service: IAddressService,
        session: AsyncSession,
    ):
        self._repository = repository
        self._mapper = mapper
        self._address_service = address_service
        self._session = session

    async def create(self, dto: ClientCreate) -> ClientResponse:
        address = await self._address_service.get_by_id(dto.address_id)
        if address is None:
            raise ValueError(f"Address with id {dto.address_id} not found")

        client = self._mapper.to_entity(dto, registration_date=date.today())
        saved = await self._repository.create(client)
        await self._session.commit()
        await self._session.refresh(saved)
        return self._mapper.to_dto(saved)

    async def get_by_id(self, client_id: UUID) -> Optional[ClientResponse]:
        client = await self._repository.get_by_id(client_id)
        if client is None:
            return None
        return self._mapper.to_dto(client)

    async def get_all(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[ClientResponse]:
        clients = await self._repository.get_all(limit=limit, offset=offset)
        return [self._mapper.to_dto(client) for client in clients]

    async def find_by_name(
        self, name: Optional[str] = None, surname: Optional[str] = None
    ) -> List[ClientResponse]:
        clients = await self._repository.find_by_name(name=name, surname=surname)
        return [self._mapper.to_dto(client) for client in clients]

    async def update_address(
        self, client_id: UUID, address_dto: AddressUpdate
    ) -> Optional[ClientResponse]:
        client = await self._repository.get_by_id(client_id)
        if client is None:
            return None

        updated_address = await self._address_service.update(
            client.address_id, address_dto
        )
        if updated_address is None:
            return None

        await self._session.commit()
        await self._session.refresh(client)
        return self._mapper.to_dto(client)

    async def delete(self, client_id: UUID) -> bool:
        client = await self._repository.get_by_id(client_id)
        if client is None:
            return False
        await self._repository.delete(client)
        await self._session.commit()
        return True
