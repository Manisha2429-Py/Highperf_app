# repository.py
from typing import List, Optional
from sqlmodel import SQLModel, select # type: ignore
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from models import Item
import os

DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# Async engine + sessionmaker
engine = create_async_engine(DATABASE_URL, echo=False, future=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    # create tables if not exist
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

# CRUD helpers
async def create_item(session: AsyncSession, name: str, vector: str) -> Item:
    item = Item(name=name, vector=vector)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item

async def list_items(session: AsyncSession) -> List[Item]:
    q = select(Item)
    result = await session.execute(q)
    return result.scalars().all()

async def get_item(session: AsyncSession, item_id: int) -> Optional[Item]:
    return await session.get(Item, item_id)
