from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, HTTPException
from src.proto.auth_pb2 import EmailPass, User, UserEmail
from src.proto.auth_pb2_grpc import AuthStub
from src.schema.auth import (
    StatusResponse,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserReset,
)

router = APIRouter()


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201,
    summary="Регистрация пользователя",
)
@inject
async def register(stub: FromDishka[AuthStub], dto: UserRegister) -> TokenResponse:
    try:
        response = await stub.RegUser(
            User(
                email=dto.email,
                firstName=dto.first_name,
                lastName=dto.last_name,
                phone=dto.phone,
                password=dto.password,
            )
        )
        if not response.auth:
            raise HTTPException(
                status_code=400, detail="User already exists or registration failed"
            )
        return TokenResponse(token=response.token, email=dto.email)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/auth", response_model=TokenResponse, summary="Авторизация пользователя")
@inject
async def auth(stub: FromDishka[AuthStub], dto: UserLogin) -> TokenResponse:
    try:
        response = await stub.AuthUser(
            EmailPass(email=dto.email, password=dto.password)
        )
        if not response.auth:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        return TokenResponse(token=response.token, email=dto.email)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/reset", response_model=StatusResponse, summary="Восстановление пароля")
@inject
async def reset(stub: FromDishka[AuthStub], dto: UserReset) -> StatusResponse:
    try:
        response = await stub.ResetPassword(UserEmail(email=dto.email))
        if not response.ok:
            raise HTTPException(
                status_code=404,
                detail=response.email,
            )
        return StatusResponse(ok=response.ok)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
