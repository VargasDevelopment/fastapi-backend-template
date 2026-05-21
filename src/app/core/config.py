from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    APP_NAME: str = "FastAPI Backend"
    ENVIRONMENT: str = "local"
    API_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "sqlite:///./app.db"

    SECRET_KEY: str = Field(..., min_length=16)
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 12 * 60

    AUTH_COOKIE_NAME: str = "access_token"
    AUTH_ENABLE_DEV_LOGIN: bool = True

    CORS_ORIGINS: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    @property
    def secure_cookies(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
