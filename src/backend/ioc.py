import os
from typing import AsyncIterable

import grpc
from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession
from src.db import AsyncSessionLocal
from src.mapper.address_mapper import AddressMapper
from src.mapper.client_mapper import ClientMapper
from src.mapper.image_mapper import ImageMapper
from src.mapper.product_mapper import ProductMapper
from src.mapper.supplier_mapper import SupplierMapper
from src.proto.auth_pb2_grpc import AuthStub
from src.repository.address_repository import AddressRepository, IAddressRepository
from src.repository.client_repository import ClientRepository, IClientRepository
from src.repository.image_repository import IImageRepository, ImageRepository
from src.repository.product_repository import IProductRepository, ProductRepository
from src.repository.supplier_repository import ISupplierRepository, SupplierRepository
from src.services.address_service import AddressService, IAddressService
from src.services.client_service import ClientService, IClientService
from src.services.image_service import IImageService, ImageService
from src.services.product_service import IProductService, ProductService
from src.services.supplier_service import ISupplierService, SupplierService


class AppProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def get_session(self) -> AsyncIterable[AsyncSession]:
        async with AsyncSessionLocal() as session:
            yield session

    @provide(scope=Scope.APP)
    def get_grpc(self) -> AuthStub:
        auth_service_url = os.getenv("AUTH_SERVICE_URL", "auth_service:50051")
        channel = grpc.aio.insecure_channel(auth_service_url)
        return AuthStub(channel)

    address_mapper = provide(AddressMapper, scope=Scope.APP)
    client_mapper = provide(ClientMapper, scope=Scope.APP)
    image_mapper = provide(ImageMapper, scope=Scope.APP)
    product_mapper = provide(ProductMapper, scope=Scope.APP)
    supplier_mapper = provide(SupplierMapper, scope=Scope.APP)

    address_repo = provide(
        AddressRepository, scope=Scope.REQUEST, provides=IAddressRepository
    )
    client_repo = provide(
        ClientRepository, scope=Scope.REQUEST, provides=IClientRepository
    )
    image_repo = provide(
        ImageRepository, scope=Scope.REQUEST, provides=IImageRepository
    )
    product_repo = provide(
        ProductRepository, scope=Scope.REQUEST, provides=IProductRepository
    )
    supplier_repo = provide(
        SupplierRepository, scope=Scope.REQUEST, provides=ISupplierRepository
    )

    address_service = provide(
        AddressService, scope=Scope.REQUEST, provides=IAddressService
    )
    client_service = provide(
        ClientService, scope=Scope.REQUEST, provides=IClientService
    )
    image_service = provide(ImageService, scope=Scope.REQUEST, provides=IImageService)
    product_service = provide(
        ProductService, scope=Scope.REQUEST, provides=IProductService
    )
    supplier_service = provide(
        SupplierService, scope=Scope.REQUEST, provides=ISupplierService
    )
