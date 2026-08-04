from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, HTTPException
from src.auth.dependencies import require_auth
from src.schema.address import AddressCreate, AddressResponse, AddressUpdate
from src.services.address_service import IAddressService

router = APIRouter(prefix="/addresses")


@router.post(
    "", response_model=AddressResponse, status_code=201, summary="Создать адрес"
)
@inject
async def create_address(
    service: FromDishka[IAddressService],
    address: AddressCreate,
    current_user: str = Depends(require_auth),
) -> AddressResponse:
    try:
        return await service.create(address)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/{address_id}", response_model=AddressResponse, summary="Получить адрес по ID"
)
@inject
async def get_address(
    service: FromDishka[IAddressService],
    address_id: UUID,
    current_user: str = Depends(require_auth),
) -> AddressResponse:
    address = await service.get_by_id(address_id)
    if address is None:
        raise HTTPException(status_code=404, detail="Address not found")
    return address


@router.patch("/{address_id}", response_model=AddressResponse, summary="Изменить адрес")
@inject
async def update_address(
    service: FromDishka[IAddressService],
    address_id: UUID,
    address_dto: AddressUpdate,
    current_user: str = Depends(require_auth),
) -> AddressResponse:
    updated = await service.update(address_id, address_dto)
    if updated is None:
        raise HTTPException(status_code=404, detail="Address not found")
    return updated


@router.delete("/{address_id}", status_code=204, summary="Удалить адрес")
@inject
async def delete_address(
    service: FromDishka[IAddressService],
    address_id: UUID,
    current_user: str = Depends(require_auth),
):
    deleted = await service.delete(address_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Address not found")
