from typing import List
from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from src.auth.dependencies import require_auth
from src.schema.product import ProductCreate, ProductDecrease, ProductResponse
from src.services.image_service import IImageService
from src.services.product_service import IProductService

router = APIRouter(prefix="/products")


@router.post(
    "", response_model=ProductResponse, status_code=201, summary="Создать товар"
)
@inject
async def create_product(
    service: FromDishka[IProductService],
    dto: ProductCreate,
    current_user: str = Depends(require_auth),
) -> ProductResponse:
    try:
        return await service.create(dto)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch(
    "/{product_id}/decrease",
    response_model=ProductResponse,
    summary="Уменьшить количество товара",
)
@inject
async def decrease_product_quantity(
    service: FromDishka[IProductService],
    product_id: UUID,
    decrease_dto: ProductDecrease,
    current_user: str = Depends(require_auth),
) -> ProductResponse:
    try:
        product = await service.decrease_stock(product_id, decrease_dto.decrease_by)
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "", response_model=List[ProductResponse], summary="Получить все доступные товары"
)
@inject
async def get_products(
    service: FromDishka[IProductService], current_user: str = Depends(require_auth)
) -> List[ProductResponse]:
    return await service.get_all()


@router.get(
    "/{product_id}", response_model=ProductResponse, summary="Получить товар по ID"
)
@inject
async def get_product(
    service: FromDishka[IProductService],
    product_id: UUID,
    current_user: str = Depends(require_auth),
) -> ProductResponse:
    product = await service.get_by_id(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.delete("/{product_id}", status_code=204, summary="Удалить товар")
@inject
async def delete_product(
    service: FromDishka[IProductService],
    product_id: UUID,
    current_user: str = Depends(require_auth),
):
    deleted = await service.delete(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")


@router.get("/{product_id}/image", summary="Получить изображение товара")
@inject
async def get_product_image(
    image_service: FromDishka[IImageService],
    product_id: UUID,
    current_user: str = Depends(require_auth),
):

    image_data = await image_service.get_by_product_id(product_id)
    if image_data is None:
        raise HTTPException(status_code=404, detail="Product image not found")
    return Response(
        content=image_data,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="product_{product_id}_image.jpg"'
        },
    )
