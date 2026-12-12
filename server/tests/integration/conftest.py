"""Database fixtures for memory integration tests."""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from tests.integration.db_harness import MEMORY_TABLES
from tests.integration.db_harness import admin_database_url as admin_database_url
from tests.integration.db_harness import memory_database_url as memory_database_url

TRUNCATE = "TRUNCATE TABLE " + ", ".join(MEMORY_TABLES) + " RESTART IDENTITY CASCADE"


class MemoryDatabase:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine
        self.factory = async_sessionmaker(engine, expire_on_commit=False)

    def session(self) -> AsyncSession:
        return self.factory()


@pytest.fixture
async def db(memory_database_url: str) -> AsyncIterator[MemoryDatabase]:
    engine = create_async_engine(memory_database_url, pool_size=5)
    async with engine.begin() as conn:
        await conn.execute(text(TRUNCATE))
    try:
        yield MemoryDatabase(engine)
    finally:
        await engine.dispose()
