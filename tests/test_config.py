import pytest

from pydantic import ValidationError


def get_settings_class(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "test-token")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+asyncpg://user:pass@localhost:5432/test",
    )
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.delenv("YANDEX_MODEL", raising=False)
    from core.config import Settings

    return Settings


def test_settings_reject_blank_required_values(monkeypatch):
    settings_class = get_settings_class(monkeypatch)

    with pytest.raises(ValidationError):
        settings_class(
            BOT_TOKEN="   ",
            DATABASE_URL="postgresql+asyncpg://user:pass@localhost:5432/test",
            _env_file=None,
        )

    with pytest.raises(ValidationError):
        settings_class(
            BOT_TOKEN="test-token",
            DATABASE_URL="   ",
            _env_file=None,
        )


def test_settings_accept_required_values_and_defaults(monkeypatch):
    settings_class = get_settings_class(monkeypatch)
    settings = settings_class(
        BOT_TOKEN="123456:ABCDEF",
        DATABASE_URL="postgresql+asyncpg://user:pass@localhost:5432/app",
        _env_file=None,
    )

    assert settings.BOT_TOKEN == "123456:ABCDEF"
    assert settings.DEBUG is False
    assert settings.YANDEX_MODEL == "yandexgpt-lite"
