from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.image import Image
from src.models.product import Product


class IImageRepository(ABC):
    @abstractmethod
    async def create(self, image: Image) -> Image:
        pass

    @abstractmethod
    async def get_by_id(self, image_id: UUID) -> Optional[Image]:
        pass

    @abstractmethod
    async def get_by_product_id(self, product_id: UUID) -> Optional[Image]:
        pass

    @abstractmethod
    async def update(self, image: Image) -> Image:
        pass

    @abstractmethod
    async def delete(self, image: Image) -> None:
        pass


class ImageRepository(IImageRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, image: Image) -> Image:
        self._session.add(image)
        return image

    async def get_by_id(self, image_id: UUID) -> Optional[Image]:
        statement = select(Image).where(Image.id == image_id)
        result = await self._session.execute(statement)
        return result.scalar_one_or_none()

    async def get_by_product_id(self, product_id: UUID) -> Optional[Image]:
        product_statement = select(Product).where(Product.id == product_id)
        result = await self._session.execute(product_statement)
        product = result.scalar_one_or_none()

        if product is None or product.image_id is None:
            return None

        return await self.get_by_id(product.image_id)

    async def update(self, image: Image) -> Image:
        return image

    async def delete(self, image: Image) -> None:
        await self._session.delete(image)
