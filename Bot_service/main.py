import asyncio

from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command, F
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.database import Base, async_session_maker, engine
from core.logger import logger
from core.models import Message as UserMessage, User
from services.llm import yandex_ai_bot


bot = Bot(token=settings.BOT_TOKEN)
dp = Dispatcher()
router = Router()


async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
) -> User:
    result = await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = result.scalar_one_or_none()

    if user:
        return user

    user = User(
        telegram_id=telegram_id,
        username=username,
        first_name=first_name or "Unknown",
        last_name=last_name,
        is_active=True,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


@router.message(Command("start"))
async def start_handler(message: types.Message):
    sender = message.from_user
    if sender is None:
        return

    try:
        async with async_session_maker() as session:
            await get_or_create_user(
                session=session,
                telegram_id=sender.id,
                username=sender.username,
                first_name=sender.first_name,
                last_name=sender.last_name,
            )
    except SQLAlchemyError:
        logger.exception("Не удалось сохранить пользователя при /start")
        await message.answer(
            "❌ Не удалось подключиться к базе данных. Попробуйте позже."
        )
        return

    user_name = sender.first_name or "друг"
    logger.info(f"Пользователь {user_name} запустил бота")
    await message.answer(f"👋 Привет, {user_name}!")


@router.message(Command("help"))
async def help_handler(message: types.Message):
    await message.answer(
        "📋 Доступные команды:\n"
        "/start — начать\n"
        "/help — помощь"
    )


@router.message(F.text)
async def text_handler(message: types.Message):
    sender = message.from_user
    if sender is None or message.text is None:
        return

    telegram_id = sender.id
    text = message.text

    try:
        async with async_session_maker() as session:
            result = await session.execute(
                select(User).where(User.telegram_id == telegram_id)
            )
            user = result.scalar_one_or_none()
            if not user:
                await message.answer(
                    "❌ Пользователь не найден. Сначала нажмите /start."
                )
                return

            user_id = user.id
            user_message = UserMessage(user_id=user_id, role="user", content=text)
            session.add(user_message)
            await session.commit()

            result = await session.execute(
                select(UserMessage)
                .where(UserMessage.user_id == user_id)
                .order_by(UserMessage.created_at.desc(), UserMessage.id.desc())
                .limit(10)
            )
            history_messages = list(result.scalars().all())
            history_messages.reverse()

        logger.info(f"Сообщение от @{sender.username}: {text[:50]}...")
        history = "\n".join(
            f"{'Пользователь' if msg.role == 'user' else 'Ассистент'}: {msg.content}"
            for msg in history_messages
        )
        prompt = f"{history}\nАссистент:"
        answer = await yandex_ai_bot(
            prompt,
            system_prompt="Ты дружелюбный ассистент. Отвечай кратко и по делу.",
        )

        async with async_session_maker() as session:
            assistant_message = UserMessage(
                user_id=user_id,
                role="assistant",
                content=answer,
            )
            session.add(assistant_message)
            await session.commit()

        logger.info(f"Ответ ИИ: {answer[:50]}...")
        await message.answer(answer)
    except SQLAlchemyError:
        logger.exception("Ошибка базы данных при обработке сообщения")
        await message.answer("❌ Произошла ошибка. Попробуйте позже.")


async def run_bot():
    dp.include_router(router)
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        logger.info("🚀 Бот запущен")
        await dp.start_polling(bot)
    finally:
        await engine.dispose()


def main():
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()