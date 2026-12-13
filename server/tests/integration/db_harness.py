"""Postgres for memory tests.

``TEST_DATABASE_URL`` is an admin URL (database ``postgres``) used when Docker
is not available. Otherwise the tests start Postgres 16 with testcontainers.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import uuid
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import asyncpg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.engine import make_url

SERVER_ROOT = Path(__file__).resolve().parents[2]
MEMORY_TABLES = (
    "customers",
    "customer_facts",
    "calls",
    "turns",
    "call_events",
    "call_summaries",
    "leads",
    "callbacks",
    "call_evals",
    "personas",
    "prompt_versions",
)
EXPECTED_INDEXES = (
    "uq_customers_visitor_id",
    "uq_customers_phone_e164",
    "ix_customer_facts_customer_id_key",
    "ix_calls_started_at",
    "ix_turns_call_id_index",
    "ix_call_events_call_id_ts",
    "ix_call_events_type_ts",
    "uq_leads_call_id_card_id",
)


def to_asyncpg_url(url: str) -> str:
    parsed = make_url(url)
    return parsed.set(drivername="postgresql+asyncpg").render_as_string(hide_password=False)


def asyncpg_dsn(url: str) -> str:
    parsed = make_url(to_asyncpg_url(url))
    return parsed.set(drivername="postgresql").render_as_string(hide_password=False)


def with_database(url: str, name: str) -> str:
    parts = urlsplit(to_asyncpg_url(url))
    return urlunsplit(parts._replace(path=f"/{name}"))


def alembic_config(url: str) -> Config:
    cfg = Config(str(SERVER_ROOT / "alembic.ini"))
    cfg.attributes["database_url"] = to_asyncpg_url(url)
    return cfg


def docker_ready() -> bool:
    if shutil.which("docker") is None:
        return False
    try:
        result = subprocess.run(
            ["docker", "info"],
            check=False,
            capture_output=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def run_blocking(coro: object) -> object:
    """Run a coroutine from a synchronous fixture, even if a loop is active."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)  # type: ignore[arg-type]
    import concurrent.futures

    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        return pool.submit(asyncio.run, coro).result()  # type: ignore[arg-type]


async def create_database(admin_url: str, name: str) -> None:
    conn = await asyncpg.connect(asyncpg_dsn(admin_url))
    try:
        await conn.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
        await conn.execute(f'CREATE DATABASE "{name}"')
    finally:
        await conn.close()


async def drop_database(admin_url: str, name: str) -> None:
    conn = await asyncpg.connect(asyncpg_dsn(admin_url))
    try:
        await conn.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
    finally:
        await conn.close()


async def public_tables(url: str) -> set[str]:
    conn = await asyncpg.connect(asyncpg_dsn(url))
    try:
        rows = await conn.fetch("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
    finally:
        await conn.close()
    return {str(row["tablename"]) for row in rows}


async def public_indexes(url: str) -> set[str]:
    conn = await asyncpg.connect(asyncpg_dsn(url))
    try:
        rows = await conn.fetch("SELECT indexname FROM pg_indexes WHERE schemaname = 'public'")
    finally:
        await conn.close()
    return {str(row["indexname"]) for row in rows}


@pytest.fixture(scope="session")
def admin_database_url() -> Iterator[str]:
    explicit = os.environ.get("TEST_DATABASE_URL", "").strip()
    if explicit:
        yield to_asyncpg_url(explicit)
        return
    if docker_ready():
        os.environ.setdefault("TESTCONTAINERS_RYUK_DISABLED", "true")
        from testcontainers.community.postgres import PostgresContainer

        with PostgresContainer("postgres:16") as postgres:
            yield with_database(postgres.get_connection_url(), "postgres")
        return
    pytest.fail(
        "Postgres is required for memory tests. Docker is not available for "
        "testcontainers, and TEST_DATABASE_URL is not set."
    )


@pytest.fixture(scope="session")
def memory_database_url(admin_database_url: str) -> Iterator[str]:
    name = f"cardagent_memory_{uuid.uuid4().hex[:8]}"
    run_blocking(create_database(admin_database_url, name))
    url = with_database(admin_database_url, name)
    command.upgrade(alembic_config(url), "head")
    try:
        yield url
    finally:
        run_blocking(drop_database(admin_database_url, name))
