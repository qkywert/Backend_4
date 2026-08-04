from pydantic import BaseModel, Field


class UserRegister(BaseModel):
    email: str = Field(..., description="Email пользователя")
    first_name: str = Field(..., min_length=1, max_length=50, description="Имя")
    last_name: str = Field(..., min_length=1, max_length=50, description="Фамилия")
    phone: str = Field(..., min_length=1, max_length=30, description="Телефон")
    password: str = Field(..., min_length=6, description="Пароль")


class UserLogin(BaseModel):
    email: str = Field(..., description="Email пользователя")
    password: str = Field(..., description="Пароль")


class UserReset(BaseModel):
    email: str = Field(..., description="Email для сброса пароля")


class TokenResponse(BaseModel):
    token: str = Field(..., description="JWT-токен авторизации")
    email: str = Field(..., description="Email пользователя")


class StatusResponse(BaseModel):
    ok: bool = Field(..., description="Статус операции")
