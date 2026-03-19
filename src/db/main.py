from typing import AsyncGenerator
from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine
from ..config import Config
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker

# Create Asynch Engine for database
async_engine = create_async_engine(url= Config.DATABASE_URL, echo = False)

async def init_db():
    async with async_engine.begin() as conn:
         from ..books.models import Book
         await conn.run_sync(SQLModel.metadata.create_all)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
     async with AsyncSession(bind = async_engine,expire_on_commit = False) as session:
          yield session
