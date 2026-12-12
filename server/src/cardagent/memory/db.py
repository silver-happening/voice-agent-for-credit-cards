"""Async SQLAlchemy engine for ``DATABASE_URL``.

The dev default matches ``infra/docker-compose.dev.yml``: Postgres 16 on
localhost, database ``cardagent``, user ``app``. That password is the local
compose default, not a production secret.
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

DEFAULT_DATABASE_URL = "postgresql+asyncpg://app:app@127.0.0.1:5432/cardagent"


def database_url() -> str:
    """Return ``DATABASE_URL`` or the local compose URL."""
    configured = os.environ.get("DATABASE_URL", "").strip()
    return configured or DEFAULT_DATABASE_URL


def create_db_engine(url: str | None = None) -> AsyncEngine:
    """Create an async engine. Callers own its lifetime."""
    return create_async_engine(url or database_url(), pool_pre_ping=True)


def session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def session_scope(url: str | None = None) -> AsyncIterator[AsyncSession]:
    """Open a session and commit, or roll back when the body raises."""
    engine = create_db_engine(url)
    factory = session_factory(engine)
    try:
        async with factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
    finally:
        await engine.dispose()
