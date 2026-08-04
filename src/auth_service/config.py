import os

class AuthConfig:
    # Своя БД на порту 5433
    DATABASE_URL = os.getenv("AUTH_DATABASE_URL")
    
    JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me-in-production")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))
    GRPC_PORT = os.getenv("GRPC_PORT", "50051")