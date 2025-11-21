from typing import AsyncGenerator

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from src.models.core.base import Base
from src.config.environment import settings

engine = create_async_engine(
    settings.DATABASE_URL, future=True, echo=True, poolclass=NullPool
)
async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    session = async_session()
    try:
        yield session
    except SQLAlchemyError:
        raise
    finally:
        await session.close()
