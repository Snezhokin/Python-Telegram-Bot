from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    BOT_TOKEN: str = Field(..., min_length=1)
    DATABASE_URL: str = Field(..., min_length=1)
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    YANDEX_API_KEY: str = ""
    YANDEX_MODEL: str = "yandexgpt-lite"
    YANDEX_FOLDER_ID: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        str_strip_whitespace=True,
    )

settings = Settings()