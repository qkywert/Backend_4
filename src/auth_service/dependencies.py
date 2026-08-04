from typing import AsyncIterable
from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession
from .db import AsyncSessionLocal
from .repositories.user_repository import UserRepository
from .services.auth_service import AuthService


class AuthProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def get_session(self) -> AsyncIterable[AsyncSession]:
        async with AsyncSessionLocal() as session:
            yield session
    
    @provide(scope=Scope.REQUEST)
    def get_auth_service(self, session: AsyncSession) -> AuthService:
        repo = UserRepository(session)
        return AuthService(repo, session)