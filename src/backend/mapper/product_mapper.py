from datetime import date
from typing import Optional

from src.models.product import Product
from src.schema.product import ProductCreate, ProductResponse, ProductUpdate


class ProductMapper:
    @staticmethod
    def to_entity(
        dto: ProductCreate, last_update_date: Optional[date] = None
    ) -> Product:
        return Product(
            name=dto.name,
            category=dto.category,
            price=dto.price,
            available_stock=dto.available_stock,
            last_update_date=last_update_date or dto.last_update_date,
            supplier_id=dto.supplier_id,
            image_id=dto.image_id,
        )

    @staticmethod
    def apply_updates(instance: Product, dto: ProductUpdate) -> Product:
        if dto.name is not None:
            instance.name = dto.name
        if dto.category is not None:
            instance.category = dto.category
        if dto.price is not None:
            instance.price = dto.price
        if dto.available_stock is not None:
            instance.available_stock = dto.available_stock
        if dto.last_update_date is not None:
            instance.last_update_date = dto.last_update_date
        if dto.supplier_id is not None:
            instance.supplier_id = dto.supplier_id
        if dto.image_id is not None:
            instance.image_id = dto.image_id
        return instance

    @staticmethod
    def to_dto(instance: Product) -> ProductResponse:
        return ProductResponse.model_validate(instance)
