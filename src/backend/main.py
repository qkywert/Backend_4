from contextlib import asynccontextmanager

from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from src.auth.middleware import AuthMiddleware
from src.db import init_db
from src.ioc import AppProvider
from src.routers import (
    address_router,
    auth_router,
    client_router,
    image_router,
    product_router,
    supplier_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await app.state.dishka_container.close()


app = FastAPI(
    title="ShopAPI",
    description="REST API для магазина",
    version="1.0.0",
    docs_url="/api/v1/",
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
)
app.add_middleware(AuthMiddleware)
container = make_async_container(AppProvider())
setup_dishka(container, app)


app.include_router(address_router.router, prefix="/api/v1", tags=["addresses"])
app.include_router(client_router.router, prefix="/api/v1", tags=["clients"])
app.include_router(product_router.router, prefix="/api/v1", tags=["products"])
app.include_router(supplier_router.router, prefix="/api/v1", tags=["suppliers"])
app.include_router(image_router.router, prefix="/api/v1", tags=["images"])
app.include_router(auth_router.router, prefix="/api/v1", tags=["auth"])


import socket


@app.get("/", tags=["root"])
@app.get("/api/v1/info/", tags=["root"])
def read_root():
    return {
        "message": "Welcome to ShopAPI",
        "server_id": socket.gethostname(),
        "docs": "/api/v1/docs",
        "version": "1.0.0",
        "endpoints": {
            "addresses": "/api/v1/addresses",
            "clients": "/api/v1/clients",
            "products": "/api/v1/products",
            "suppliers": "/api/v1/suppliers",
            "images": "/api/v1/images",
        },
    }


# http://127.0.0.1:8000/
# http://localhost:8000/swagger/index.html


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app)
