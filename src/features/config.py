"""Application configuration via environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Load config from env with .env file support."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Database - set DATABASE_URL to override
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/features"


def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
