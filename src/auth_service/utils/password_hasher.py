import bcrypt

class PasswordHasher:
    "Класс для хэширования и проверки паролей"
    
    @staticmethod
    def hash_password(password: str) -> str:
        "Хэширует пароль с солью"
        return bcrypt.hashpw(
            password.encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        "Проверяет пароль на соответствие хэшу"
        return bcrypt.checkpw(
            password.encode('utf-8'), 
            password_hash.encode('utf-8')
        )