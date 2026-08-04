from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from src.auth.dependencies import require_auth
from src.schema.image import ImageResponse
from src.services.image_service import IImageService

router = APIRouter(prefix="/images")


@router.post(
    "", response_model=ImageResponse, status_code=201, summary="Добавить изображение"
)
@inject
async def create_image(
    service: FromDishka[IImageService],
    product_id: UUID = Form(..., description="ID товара"),
    file: UploadFile = File(..., description="Изображение"),
    current_user: str = Depends(require_auth),
):
    try:
        image_data = await file.read()
        return await service.create(image_data, product_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{image_id}", response_model=ImageResponse, summary="Изменить изображение")
@inject
async def update_image(
    service: FromDishka[IImageService],
    image_id: UUID,
    file: UploadFile = File(..., description="Новое изображение"),
    current_user: str = Depends(require_auth),
):
    image_data = await file.read()
    updated = await service.update(image_id, image_data)
    if updated is None:
        raise HTTPException(status_code=404, detail="Image not found")
    return updated


@router.delete("/{image_id}", status_code=204, summary="Удалить изображение")
@inject
async def delete_image(
    service: FromDishka[IImageService],
    image_id: UUID,
    current_user: str = Depends(require_auth),
):
    deleted = await service.delete(image_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Image not found")


@router.get("/{image_id}", summary="Получить изображение по ID")
@inject
async def get_image(
    service: FromDishka[IImageService],
    image_id: UUID,
    current_user: str = Depends(require_auth),
):
    image_data = await service.get_by_id(image_id)
    if image_data is None:
        raise HTTPException(status_code=404, detail="Image not found")

    return Response(
        content=image_data,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="image_{image_id}.jpg"'},
    )
