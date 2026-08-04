from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from src.mapper.address_mapper import AddressMapper
from src.repository.address_repository import IAddressRepository
from src.schema.address import AddressCreate, AddressResponse, AddressUpdate


class IAddressService(ABC):
    @abstractmethod
    async def create(self, dto: AddressCreate) -> AddressResponse:
        pass

    @abstractmethod
    async def get_by_id(self, address_id: UUID) -> Optional[AddressResponse]:
        pass

    @abstractmethod
    async def update(
        self, address_id: UUID, dto: AddressUpdate
    ) -> Optional[AddressResponse]:
        pass

    @abstractmethod
    async def delete(self, address_id: UUID) -> bool:
        pass


class AddressService(IAddressService):
    def __init__(
        self,
        repository: IAddressRepository,
        mapper: AddressMapper,
        session: AsyncSession,
    ):
        self._repository = repository
        self._mapper = mapper
        self._session = session

    async def create(self, dto: AddressCreate) -> AddressResponse:
        address = self._mapper.to_entity(dto)
        saved = await self._repository.create(address)
        await self._session.commit()
        await self._session.refresh(saved)
        return self._mapper.to_dto(saved)

    async def get_by_id(self, address_id: UUID) -> Optional[AddressResponse]:
        address = await self._repository.get_by_id(address_id)
        if address is None:
            return None
        return self._mapper.to_dto(address)

    async def update(
        self, address_id: UUID, dto: AddressUpdate
    ) -> Optional[AddressResponse]:
        address = await self._repository.get_by_id(address_id)
        if address is None:
            return None

        updated_address = self._mapper.apply_updates(address, dto)
        saved = await self._repository.update(updated_address)
        await self._session.commit()
        await self._session.refresh(saved)
        return self._mapper.to_dto(saved)

    async def delete(self, address_id: UUID) -> bool:
        address = await self._repository.get_by_id(address_id)
        if address is None:
            return False
        await self._repository.delete(address)
        await self._session.commit()
        return True
