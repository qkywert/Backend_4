from typing import List
from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, HTTPException
from src.auth.dependencies import require_auth
from src.schema.address import AddressUpdate
from src.schema.supplier import SupplierCreate, SupplierResponse
from src.services.supplier_service import ISupplierService

router = APIRouter(prefix="/suppliers")


@router.post(
    "", response_model=SupplierResponse, status_code=201, summary="Создать поставщика"
)
@inject
async def create_supplier(
    service: FromDishka[ISupplierService],
    dto: SupplierCreate,
    current_user: str = Depends(require_auth),
):
    try:
        return await service.create(dto)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "", response_model=List[SupplierResponse], summary="Получить всех поставщиков"
)
@inject
async def get_suppliers(
    service: FromDishka[ISupplierService], current_user: str = Depends(require_auth)
):
    return await service.get_all()


@router.get(
    "/{supplier_id}",
    response_model=SupplierResponse,
    summary="Получить поставщика по ID",
)
@inject
async def get_supplier(
    service: FromDishka[ISupplierService],
    supplier_id: UUID,
    current_user: str = Depends(require_auth),
):
    supplier = await service.get_by_id(supplier_id)
    if supplier is None:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return supplier


@router.patch(
    "/{supplier_id}/address",
    response_model=SupplierResponse,
    summary="Изменить адрес поставщика",
)
@inject
async def update_supplier_address(
    service: FromDishka[ISupplierService],
    supplier_id: UUID,
    address_dto: AddressUpdate,
    current_user: str = Depends(require_auth),
):
    updated = await service.update_address(supplier_id, address_dto)
    if updated is None:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return updated


@router.delete("/{supplier_id}", status_code=204, summary="Удалить поставщика")
@inject
async def delete_supplier(
    service: FromDishka[ISupplierService],
    supplier_id: UUID,
    current_user: str = Depends(require_auth),
):
    deleted = await service.delete(supplier_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Supplier not found")
