import asyncio
from core.database import get_db_session
from core.logger import logger
from Bot_service.main import get_or_create_user

async def test_user():
    async for session in get_db_session():
        user = await get_or_create_user(
            session=session,
            telegram_id=123456789,
            username="test_user",
            first_name="Тест",
            last_name="Тестов"
        )
        logger.info(f"✅ Пользователь: {user.id}, {user.first_name}")
        break

asyncio.run(test_user())