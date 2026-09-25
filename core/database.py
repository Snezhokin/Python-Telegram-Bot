from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy.orm import declarative_base
from core.config import settings
from collections.abc import AsyncGenerator

DATABASE_URL=settings.DATABASE_URL

engine=create_async_engine(
    DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=5,
    max_overflow=10)

async_session_maker=async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base=declarative_base()

async def get_db_session()->AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session