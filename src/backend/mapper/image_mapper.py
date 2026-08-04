from typing import Optional
from uuid import UUID

from src.models.image import Image
from src.schema.image import ImageResponse


class ImageMapper:
    @staticmethod
    def to_entity(image_data: bytes) -> Image:
        return Image(image=image_data)

    @staticmethod
    def apply_updates(instance: Image, image_data: bytes) -> Image:
        instance.image = image_data
        return instance

    @staticmethod
    def to_dto(instance: Image, product_id: Optional[UUID] = None) -> ImageResponse:

        return ImageResponse(id=instance.id, product_id=product_id)
