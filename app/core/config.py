"""Настройки приложения (аналог application.properties в Spring Boot)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "library-management"
    server_port: int = 8000

    database_url: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/library_db"
    )

    secret_key: str = "dev-secret-key-change-me-in-production-0123456789"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60


settings = Settings()
