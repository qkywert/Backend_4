import jwt
from datetime import datetime, timedelta
from ..config import AuthConfig

class JWTManager:
    "Класс для работы с JWT токенами.Создание, проверка, валидация"
    
    @staticmethod
    def create_token(user_id: str, email: str) -> str:
        "Создает подписанный JWT токен"
        now = datetime.utcnow()
        
        payload = {
            "sub": str(user_id),    # standard JWT subject
            "email": email,          # email пользователя
            "iat": now,              # issued at - время выдачи
            "exp": now + timedelta(hours=AuthConfig.JWT_EXPIRATION_HOURS)  # время истечения
        }
        
        return jwt.encode(
            payload, 
            AuthConfig.JWT_SECRET, 
            algorithm=AuthConfig.JWT_ALGORITHM
        )
    
    @staticmethod
    def verify_token(token: str) -> dict | None:
        "Проверяет и декодирует JWT токен.Возвращает payload (словарь с данными) если валидный"
        try:
            return jwt.decode(
                token, 
                AuthConfig.JWT_SECRET, 
                algorithms=[AuthConfig.JWT_ALGORITHM]
            )
        except jwt.ExpiredSignatureError:
            # Токен просрочен
            return None
        except jwt.InvalidTokenError:
            # Токен невалидный (подпись не совпадает, структура битая и т.д.)
            return None
    
    @staticmethod
    def get_user_id_from_token(token: str) -> str | None:
        "Извлекает user_id из токена"
        payload = JWTManager.verify_token(token)
        if payload is None:
            return None
        return payload.get("sub")
    
    @staticmethod
    def get_email_from_token(token: str) -> str | None:
        "Извлекает email из токена"
        payload = JWTManager.verify_token(token)
        if payload is None:
            return None
        return payload.get("email")