from functools import lru_cache

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    environment: str = Field(
        default="DEVELOPMENT",
        validation_alias=AliasChoices("ENVIRONMENT", "ENV"),
    )

    secret_key: str = "change-me"
    access_token_expire_minutes: int = 1440
    jwt_algorithm: str = "HS256"

    database_url: str = "sqlite:///./donut_shop.db"

    admin_email: str | None = None
    admin_password: str | None = None
    admin_name: str = "Admin"

    daily_production_capacity_kg: int = 720
    default_donut_weight_kg: float = 0.05

    static_dir: str = "static"
    upload_subdir: str = "uploads"
    static_url_prefix: str = "/static"
    max_upload_size_mb: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        populate_by_name=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()