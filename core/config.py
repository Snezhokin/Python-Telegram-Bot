from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    BOT_TOKEN: str
    DATABASE_URL: str
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    REDIS_URL: str = "redis://localhost:6379/0"
    YANDEX_API_KEY: str = ""
    YANDEX_MODEL: str = "yandexgpt-lite"
    YANDEX_FOLDER_ID: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("BOT_TOKEN", "DATABASE_URL", "REDIS_URL", "YANDEX_API_KEY", "YANDEX_FOLDER_ID", "LOG_LEVEL", "YANDEX_MODEL", mode="before")
    @classmethod
    def strip_empty_strings(cls, value, info):
        if value is None:
            raise ValueError(f"{info.field_name} is required")
        value = str(value).strip()
        if not value and info.field_name in {"BOT_TOKEN", "DATABASE_URL"}:
            raise ValueError(f"{info.field_name} cannot be empty")
        return value


settings = Settings()


def validate_settings(cfg: Settings) -> None:
    for field_name in ("BOT_TOKEN", "DATABASE_URL"):
        value = getattr(cfg, field_name, None)
        if value is None or not str(value).strip():
            raise ValueError(f"{field_name} is missing or blank in .env")


validate_settings(settings)


def get_database_url() -> str:
    return settings.DATABASE_URL


def get_redis_url() -> str:
    return settings.REDIS_URL


def is_debug() -> bool:
    return settings.DEBUG


def get_log_level() -> str:
    return settings.LOG_LEVEL