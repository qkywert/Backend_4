from abc import ABC, abstractmethod
from typing import Optional
import secrets
import string
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.user import User
from ..repositories.user_repository import IUserRepository
from ..utils.password_hasher import PasswordHasher
from ..utils.jwt_manager import JWTManager
import logging


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("auth")


class IAuthService(ABC):
    @abstractmethod
    async def register(
        self, email: str, first_name: str, last_name: str, phone: str, password: str
    ) -> tuple[str, bool, str]:
        """Регистрация нового пользователя"""
        pass

    @abstractmethod
    async def login(self, email: str, password: str) -> tuple[str, bool, str]:
        """Аутентификация пользователя"""
        pass

    @abstractmethod
    async def change_password(
        self, email: str, old_pass: str, new_pass: str
    ) -> tuple[str, bool, str]:
        """Изменение пароля"""
        pass

    @abstractmethod
    async def reset_password(self, email: str) -> tuple[bool, str]:
        """Сброс пароля (отправка временного на почту)"""
        pass

    @abstractmethod
    async def check_auth(self, token: str) -> tuple[bool, str, Optional[str]]:
        """Проверка валидности токена. Возвращает (валидный, email, user_id)"""
        pass


class AuthService(IAuthService):
    def __init__(self, repository: IUserRepository, session: AsyncSession):
        self._repository = repository
        self._session = session

    async def register(
        self, email: str, first_name: str, last_name: str, phone: str, password: str
    ) -> tuple[str, bool, str]:
        """
        Регистрация нового пользователя.

        Шаги:
        1. Проверка, что пользователь с таким email не существует
        2. Хэширование пароля (bcrypt)
        3. Создание пользователя в БД
        4. Генерация JWT токена
        """
        # 1. Проверка существования
        existing = await self._repository.get_by_email(email)
        if existing:
            return "", False, "User already exists"

        # 2. Хэширование пароля
        hashed = PasswordHasher.hash_password(password)

        # 3. Создание пользователя
        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone,
            password_hash=hashed,
        )

        # 4. Сохранение в БД
        try:
            await self._repository.create(user)
            await self._session.commit()
        except Exception as e:
            await self._session.rollback()
            raise e

        # 5. Генерация токена
        token = JWTManager.create_token(str(user.id), user.email)
        return token, True, "User registered successfully"

    async def login(self, email: str, password: str) -> tuple[str, bool, str]:
        """
        Аутентификация пользователя.

        Шаги:
        1. Поиск пользователя по email
        2. Проверка пароля
        3. Генерация JWT токена
        """
        # 1. Поиск пользователя
        user = await self._repository.get_by_email(email)
        if not user:
            return "", False, "Invalid email or password"

        # 2. Проверка пароля
        if not PasswordHasher.verify_password(password, user.password_hash):
            return "", False, "Invalid email or password"

        # 3. Генерация токена
        token = JWTManager.create_token(str(user.id), user.email)
        return token, True, "Login successful"

    async def change_password(
        self, email: str, old_pass: str, new_pass: str
    ) -> tuple[str, bool, str]:
        """
        Изменение пароля пользователя.

        Шаги:
        1. Поиск пользователя по email
        2. Проверка старого пароля
        3. Обновление пароля
        4. Генерация нового JWT токена
        """
        # 1. Поиск пользователя
        user = await self._repository.get_by_email(email)
        if not user:
            return "", False, "User not found"

        # 2. Проверка старого пароля
        if not PasswordHasher.verify_password(old_pass, user.password_hash):
            return "", False, "Invalid old password"

        # 3. Обновление пароля
        hashed = PasswordHasher.hash_password(new_pass)
        user.password_hash = hashed

        try:
            await self._session.commit()
        except Exception as e:
            await self._session.rollback()
            raise

        # 4. Генерация нового токена
        token = JWTManager.create_token(str(user.id), user.email)
        return token, True, "Password changed successfully"

    async def reset_password(self, email: str) -> tuple[bool, str]:
        """
        Сброс пароля.

        Шаги:
        1. Поиск пользователя по email
        2. Генерация временного пароля
        3. Обновление пароля в БД
        4. Вывод временного пароля в консоль (заглушка вместо отправки на почту)
        """
        # 1. Поиск пользователя
        user = await self._repository.get_by_email(email)
        if not user:
            return False, "User not found"

        # 2. Генерация временного пароля (12 символов)
        temp_password = "".join(
            secrets.choice(string.ascii_letters + string.digits) for _ in range(12)
        )

        # 3. Обновление пароля
        hashed = PasswordHasher.hash_password(temp_password)
        user.password_hash = hashed

        try:
            await self._session.commit()
        except Exception as e:
            await self._session.rollback()
            raise e

        # 4. Заглушка вместо отправки на почту
        print(f"🔑 Временный пароль для {email}: {temp_password}")

        logger.info(f"🔑 Временный пароль для {email}: {temp_password}")

        return True, "Password reset successfully. Check console for password."

    async def check_auth(self, token: str) -> tuple[bool, str, Optional[str]]:
        """
        Проверка валидности JWT токена.

        Возвращает:
            (is_valid, email, user_id)
        """
        payload = JWTManager.verify_token(token)
        if not payload:
            return False, "", None

        email = payload.get("email", "")
        user_id = payload.get("sub", "")
        return True, email, user_id
