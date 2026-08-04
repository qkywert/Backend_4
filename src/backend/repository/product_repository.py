from abc import ABC, abstractmethod
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.product import Product


class IProductRepository(ABC):
    @abstractmethod
    async def create(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def get_by_id(self, product_id: UUID) -> Optional[Product]:
        pass

    @abstractmethod
    async def get_all(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[Product]:
        pass

    @abstractmethod
    async def delete(self, product: Product) -> None:
        pass

    @abstractmethod
    async def decrease_stock(
        self, product_id: UUID, quantity: int
    ) -> Optional[Product]:
        pass

    @abstractmethod
    async def update_image_id(
        self, product_id: UUID, image_id: Optional[UUID]
    ) -> Optional[Product]:
        pass

    @abstractmethod
    async def find_by_image_id(self, image_id: UUID) -> Optional[Product]:
        pass

    @abstractmethod
    async def unlink_all_from_image(self, image_id: UUID) -> None:
        pass


class ProductRepository(IProductRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, product: Product) -> Product:
        self._session.add(product)
        return product

    async def get_by_id(self, product_id: UUID) -> Optional[Product]:
        statement = select(Product).where(Product.id == product_id)
        result = await self._session.execute(statement)
        return result.scalar_one_or_none()

    async def get_all(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[Product]:
        statement = select(Product).order_by(Product.name)
        if offset:
            statement = statement.offset(offset)
        if limit:
            statement = statement.limit(limit)
        result = await self._session.execute(statement)
        return list(result.scalars())

    async def delete(self, product: Product) -> None:
        await self._session.delete(product)

    async def decrease_stock(
        self, product_id: UUID, quantity: int
    ) -> Optional[Product]:
        statement = select(Product).where(Product.id == product_id).with_for_update()
        result = await self._session.execute(statement)
        product = result.scalar_one_or_none()
        if product is None:
            return None

        if product.available_stock < quantity:
            raise ValueError(
                f"Недостаточно товара на складе. Доступно: {product.available_stock}, требуется: {quantity}"
            )

        product.available_stock -= quantity
        product.last_update_date = date.today()
        return product

    async def update_image_id(
        self, product_id: UUID, image_id: Optional[UUID]
    ) -> Optional[Product]:
        product = await self.get_by_id(product_id)
        if product is None:
            return None
        product.image_id = image_id
        return product

    async def find_by_image_id(self, image_id: UUID) -> Optional[Product]:
        statement = select(Product).where(Product.image_id == image_id)
        result = await self._session.execute(statement)
        return result.scalar_one_or_none()

    async def unlink_all_from_image(self, image_id: UUID) -> None:
        statement = select(Product).where(Product.image_id == image_id)
        result = await self._session.execute(statement)
        products = list(result.scalars())

        for product in products:
            product.image_id = None
