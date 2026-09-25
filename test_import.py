from core.config import settings


def mask_secret(value: str, length: int = 4) -> str:
    if not value:
        return "<empty>"
    return value[:length] + "..."


print("✅ Все импорты работают")
print(f"✅ BOT_TOKEN: {mask_secret(settings.BOT_TOKEN)}")