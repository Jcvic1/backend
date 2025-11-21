from typing import List, Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Backend"
    ENVIRONMENT: str = "development"
    PORT: int = 8000
    APP_URL: str = "http://localhost:8000"
    CLIENT_URL: str = "http://localhost:3000"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/backend"
    DATABASE_TEST_URL: str = (
        "postgresql://user:password@localhost:5432/backend_test"
    )
    JWT_SECRET: str = "jwt-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080
    JWT_REFRESH_SECRET: str = "your-refresh-token-secret"
    JWT_REFRESH_TOKEN_EXPIRE_MINUTES: int = 43200
    COOKIE_DOMAIN: Optional[str] = None
    COOKIE_PATH: str = "/"
    BCRYPT_ROUNDS: int = 12
    EMAIL_HOST: Optional[str] = None
    EMAIL_PORT: int = 587
    EMAIL_USER: Optional[str] = None
    EMAIL_PASS: Optional[str] = None
    MAX_SESSION: int = 5
    RATE_LIMIT_WINDOW_SECONDS: int = 900
    RATE_LIMIT_MAX_REQUESTS: int = 100
    LOG_LEVEL: str = "info"

    class Config:
        env_file = ".env"


settings = Settings()
