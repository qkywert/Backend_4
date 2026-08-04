from abc import ABC, abstractmethod
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from src.mapper.product_mapper import ProductMapper
from src.repository.product_repository import IProductRepository
from src.schema.product import ProductCreate, ProductResponse
from src.services.supplier_service import ISupplierService


class IProductService(ABC):
    @abstractmethod
    async def create(self, dto: ProductCreate) -> ProductResponse:
        pass

    @abstractmethod
    async def get_by_id(self, product_id: UUID) -> Optional[ProductResponse]:
        pass

    @abstractmethod
    async def get_all(self) -> List[ProductResponse]:
        pass

    @abstractmethod
    async def decrease_stock(
        self, product_id: UUID, quantity: int
    ) -> Optional[ProductResponse]:
        pass

    @abstractmethod
    async def delete(self, product_id: UUID) -> bool:
        pass


class ProductService(IProductService):
    def __init__(
        self,
        repository: IProductRepository,
        mapper: ProductMapper,
        supplier_service: ISupplierService,
        session: AsyncSession,
    ):
        self._repository = repository
        self._mapper = mapper
        self._supplier_service = supplier_service
        self._session = session

    async def create(self, dto: ProductCreate) -> ProductResponse:
        supplier = await self._supplier_service.get_by_id(dto.supplier_id)
        if supplier is None:
            raise ValueError(f"Supplier with id {dto.supplier_id} not found")

        product = self._mapper.to_entity(
            dto, last_update_date=dto.last_update_date or date.today()
        )
        saved = await self._repository.create(product)
        await self._session.commit()
        await self._session.refresh(saved)
        return self._mapper.to_dto(saved)

    async def get_by_id(self, product_id: UUID) -> Optional[ProductResponse]:
        product = await self._repository.get_by_id(product_id)
        if product is None:
            return None
        return self._mapper.to_dto(product)

    async def get_all(self) -> List[ProductResponse]:
        products = await self._repository.get_all()
        return [self._mapper.to_dto(product) for product in products]

    async def decrease_stock(
        self, product_id: UUID, quantity: int
    ) -> Optional[ProductResponse]:
        # В репозитории decrease_stock может бросить ValueError при нехватке товара
        product = await self._repository.decrease_stock(product_id, quantity)
        if product is None:
            return None
        await self._session.commit()
        await self._session.refresh(product)
        return self._mapper.to_dto(product)

    async def delete(self, product_id: UUID) -> bool:
        product = await self._repository.get_by_id(product_id)
        if product is None:
            return False
        await self._repository.delete(product)
        await self._session.commit()
        return True
