from typing import List, Optional
from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, HTTPException, Query
from src.auth.dependencies import require_auth
from src.schema.address import AddressUpdate
from src.schema.client import ClientCreate, ClientResponse
from src.services.client_service import IClientService

router = APIRouter(prefix="/clients")


@router.post(
    "", response_model=ClientResponse, status_code=201, summary="Создать клиента"
)
@inject
async def create_client(
    service: FromDishka[IClientService],
    dto: ClientCreate,
    current_user: str = Depends(require_auth),
) -> ClientResponse:
    try:
        return await service.create(dto)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=List[ClientResponse], summary="Получить клиентов")
@inject
async def get_clients(
    service: FromDishka[IClientService],
    name: Optional[str] = Query(None, description="Имя клиента для поиска"),
    surname: Optional[str] = Query(None, description="Фамилия клиента для поиска"),
    limit: Optional[int] = Query(None, ge=1, description="Лимит для пагинации"),
    offset: Optional[int] = Query(None, ge=0, description="Смещение для пагинации"),
    current_user: str = Depends(require_auth),
):
    if name or surname:
        return await service.find_by_name(name=name, surname=surname)
    return await service.get_all(limit=limit, offset=offset)


@router.get(
    "/{client_id}", response_model=ClientResponse, summary="Получить клиента по ID"
)
@inject
async def get_client(
    service: FromDishka[IClientService],
    client_id: UUID,
    current_user: str = Depends(require_auth),
):
    client = await service.get_by_id(client_id)
    if client is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


@router.patch(
    "/{client_id}/address",
    response_model=ClientResponse,
    summary="Изменить адрес клиента",
)
@inject
async def update_client_address(
    service: FromDishka[IClientService],
    client_id: UUID,
    address_dto: AddressUpdate,
    current_user: str = Depends(require_auth),
):
    updated = await service.update_address(client_id, address_dto)
    if updated is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return updated


@router.delete("/{client_id}", status_code=204, summary="Удалить клиента")
@inject
async def delete_client(
    service: FromDishka[IClientService],
    client_id: UUID,
    current_user: str = Depends(require_auth),
):
    deleted = await service.delete(client_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Client not found")
