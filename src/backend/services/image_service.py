from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from src.mapper.image_mapper import ImageMapper
from src.repository.image_repository import IImageRepository
from src.repository.product_repository import IProductRepository
from src.schema.image import ImageResponse


class IImageService(ABC):
    @abstractmethod
    async def create(self, image_data: bytes, product_id: UUID) -> ImageResponse:
        pass

    @abstractmethod
    async def update(
        self, image_id: UUID, image_data: bytes
    ) -> Optional[ImageResponse]:
        pass

    @abstractmethod
    async def delete(self, image_id: UUID) -> bool:
        pass

    @abstractmethod
    async def get_by_product_id(self, product_id: UUID) -> Optional[bytes]:
        pass

    @abstractmethod
    async def get_by_id(self, image_id: UUID) -> Optional[bytes]:
        pass

    @abstractmethod
    async def get_by_id_as_dto(self, image_id: UUID) -> Optional[ImageResponse]:
        pass


class ImageService(IImageService):
    def __init__(
        self,
        repository: IImageRepository,
        mapper: ImageMapper,
        product_repository: IProductRepository,
        session: AsyncSession,
    ):
        self._repository = repository
        self._mapper = mapper
        self._product_repository = product_repository
        self._session = session

    async def create(self, image_data: bytes, product_id: UUID) -> ImageResponse:
        product = await self._product_repository.get_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with id {product_id} not found")

        image = self._mapper.to_entity(image_data)
        saved_image = await self._repository.create(image)
        await self._product_repository.update_image_id(product_id, saved_image.id)

        await self._session.commit()
        await self._session.refresh(saved_image)

        return self._mapper.to_dto(saved_image, product_id=product_id)

    async def update(
        self, image_id: UUID, image_data: bytes
    ) -> Optional[ImageResponse]:
        image = await self._repository.get_by_id(image_id)
        if image is None:
            return None

        updated_image = self._mapper.apply_updates(image, image_data)
        saved_image = await self._repository.update(updated_image)

        await self._session.commit()
        await self._session.refresh(saved_image)

        product_id = await self._find_product_id_by_image_id(image_id)

        return self._mapper.to_dto(saved_image, product_id=product_id)

    async def delete(self, image_id: UUID) -> bool:
        image = await self._repository.get_by_id(image_id)
        if image is None:
            return False
        await self._unlink_products_from_image(image_id)

        await self._repository.delete(image)
        await self._session.commit()
        return True

    async def get_by_product_id(self, product_id: UUID) -> Optional[bytes]:
        image = await self._repository.get_by_product_id(product_id)
        if image is None:
            return None
        return image.image

    async def get_by_id(self, image_id: UUID) -> Optional[bytes]:
        image = await self._repository.get_by_id(image_id)
        if image is None:
            return None
        return image.image

    async def get_by_id_as_dto(self, image_id: UUID) -> Optional[ImageResponse]:
        image = await self._repository.get_by_id(image_id)
        if image is None:
            return None

        product_id = await self._find_product_id_by_image_id(image_id)
        return self._mapper.to_dto(image, product_id=product_id)

    async def _find_product_id_by_image_id(self, image_id: UUID) -> Optional[UUID]:
        product = await self._product_repository.find_by_image_id(image_id)
        return product.id if product else None

    async def _unlink_products_from_image(self, image_id: UUID) -> None:
        await self._product_repository.unlink_all_from_image(image_id)
