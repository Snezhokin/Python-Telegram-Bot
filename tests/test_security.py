import pytest

from core.config import Settings, validate_settings


def test_validate_settings_rejects_blank_values():
    settings = Settings(BOT_TOKEN="   ", DATABASE_URL="   ", DEBUG=False)

    with pytest.raises(ValueError, match="BOT_TOKEN|DATABASE_URL"):
        validate_settings(settings)


def test_validate_settings_accepts_present_values():
    settings = Settings(
        BOT_TOKEN="123456:ABCDEF",
        DATABASE_URL="postgresql+asyncpg://user:pass@localhost:5432/app",
        DEBUG=False,
    )

    validate_settings(settings)
