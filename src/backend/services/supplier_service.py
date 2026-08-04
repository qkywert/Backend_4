from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from src.mapper.supplier_mapper import SupplierMapper
from src.repository.supplier_repository import ISupplierRepository
from src.schema.address import AddressUpdate
from src.schema.supplier import SupplierCreate, SupplierResponse
from src.services.address_service import IAddressService


class ISupplierService(ABC):
    @abstractmethod
    async def create(self, dto: SupplierCreate) -> SupplierResponse:
        pass

    @abstractmethod
    async def get_by_id(self, supplier_id: UUID) -> Optional[SupplierResponse]:
        pass

    @abstractmethod
    async def get_all(self) -> List[SupplierResponse]:
        pass

    @abstractmethod
    async def update_address(
        self, supplier_id: UUID, address_dto: AddressUpdate
    ) -> Optional[SupplierResponse]:
        pass

    @abstractmethod
    async def delete(self, supplier_id: UUID) -> bool:
        pass


class SupplierService(ISupplierService):
    def __init__(
        self,
        repository: ISupplierRepository,
        mapper: SupplierMapper,
        address_service: IAddressService,
        session: AsyncSession,
    ):
        self._repository = repository
        self._mapper = mapper
        self._address_service = address_service
        self._session = session

    async def create(self, dto: SupplierCreate) -> SupplierResponse:
        address = await self._address_service.get_by_id(dto.address_id)
        if address is None:
            raise ValueError(f"Address with id {dto.address_id} not found")

        supplier = self._mapper.to_entity(dto)
        saved = await self._repository.create(supplier)
        await self._session.commit()
        await self._session.refresh(saved)
        return self._mapper.to_dto(saved)

    async def get_by_id(self, supplier_id: UUID) -> Optional[SupplierResponse]:
        supplier = await self._repository.get_by_id(supplier_id)
        if supplier is None:
            return None
        return self._mapper.to_dto(supplier)

    async def get_all(self) -> List[SupplierResponse]:
        suppliers = await self._repository.get_all()
        return [self._mapper.to_dto(supplier) for supplier in suppliers]

    async def update_address(
        self, supplier_id: UUID, address_dto: AddressUpdate
    ) -> Optional[SupplierResponse]:
        supplier = await self._repository.get_by_id(supplier_id)
        if supplier is None:
            return None

        updated_address = await self._address_service.update(
            supplier.address_id, address_dto
        )
        if updated_address is None:
            return None

        await self._session.commit()
        await self._session.refresh(supplier)
        return self._mapper.to_dto(supplier)

    async def delete(self, supplier_id: UUID) -> bool:
        supplier = await self._repository.get_by_id(supplier_id)
        if supplier is None:
            return False
        await self._repository.delete(supplier)
        await self._session.commit()
        return True
