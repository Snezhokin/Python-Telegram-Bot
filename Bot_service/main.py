from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command, F
from sqlalchemy import select
from core.config import settings
from core.database import get_db_session
from core.models import User, Message as UserMessage
from core.logger import logger
import asyncio
from services.llm import yandex_ai_bot


bot=Bot(token=settings.BOT_TOKEN)
dp=Dispatcher()
router=Router()

async def get_or_create_user(
        session,
        telegram_id:int,
        username:str=None,
        first_name:str=None,
        last_name:str=None
)->User:
    result=await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user=result.scalar_one_or_none()

    if user:
        return user
    else:
        user=User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            is_active=True
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user

@router.message(Command("start"))
async def start_handler(message:types.Message):
    user_name=message.from_user.first_name
    logger.info(f"Пользователь {user_name} запустил бота")
    await message.answer(f"👋Привет {user_name}!")

@router.message(Command("help"))
async def help_handler(message:types.Message):
    await message.answer(
        "📋 Доступные команды:\n"
        "/start — начать\n"
        "/help — помощь")

@router.message()
async def text_handler(message:types.Message):
    try:
        if not message.text:
            return
        telegram_id=message.from_user.id
        text=message.text

        async for session in get_db_session():
            result= await session.execute(select(User).where(User.telegram_id == telegram_id))
            user=result.scalar_one_or_none() 

            if not user:
                await message.answer("❌Пользователь не найден. Пожалуйста сначала нажмите /start ")
                return

            user_message=UserMessage(
                user_id=user.id,
                role="user",
                content=text
            )
            session.add(user_message)
            await session.commit()

            logger.info(f"Сообщение от @{user.username}: {text[:50]}...")

            result=await session.execute(select(UserMessage).where(UserMessage.user_id==user.id).order_by(UserMessage.created_at.desc()).limit(10))
            history_message=result.scalars.all()
            history_message.reverse()

            history=""
            for msg in history_message:
                if msg.role == "user":
                    history += f"Пользователь: {msg.content}\n"
                else:
                    history += f"Ассистент: {msg.content}\n"
            promt = f"{history}\nАссистент:"

            answer= await yandex_ai_bot(
                promt,
                system_prompt="Ты дружелюбный ассистент. Отвечай кратко и по делу."
            )

            assistent_message=UserMessage(
                user_id=user.id,
                role="assistant",
                content=answer
            )
            session.add(assistent_message)
            await session.commit()

            logger.info(f"Ответ ИИ:{answer[:50]}...")
            break

        await message.answer(f"📝Ты написал {text}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике сообщений: {e}")
        await message.answer(f"❌Произошла ошибка. Попробуйте позже")

def main():
    dp.include_router(router)
    logger.info("🚀 Бот запущен")
    asyncio.run(dp.start_polling(bot))

if __name__ == "__main__":
    main()