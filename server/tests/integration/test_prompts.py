"""Saved prompt versions: live text, the change log, and reaching a call in progress."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from pipecat.processors.aggregators.llm_context import LLMContext

from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.prompts import (
    PromptError,
    forget_cached,
    history,
    load_prompts,
    prompt_text,
    prompt_version,
    save_prompt,
)
from cardagent.pipeline.builder import greeting_text, system_prompt
from cardagent.pipeline.live import LiveCall
from tests.integration.conftest import MemoryDatabase

CATALOG = load_catalog()


@pytest.fixture(autouse=True)
def _clean() -> Iterator[None]:
    forget_cached()
    yield
    forget_cached()


async def test_a_save_goes_live_at_once_and_is_logged(db: MemoryDatabase) -> None:
    async with db.session() as session:
        saved = await save_prompt(
            session, "greeting", "Hello, Dhwani here.", note="shorter", author="asha"
        )
        assert saved is not None
        assert saved["version"] == 1
        assert {"op": "+", "text": "Hello, Dhwani here."} in saved["changes"]
        assert greeting_text() == "Hello, Dhwani here."

        again = await save_prompt(session, "greeting", "Hello, Dhwani here.")
        assert again is None

        second = await save_prompt(session, "greeting", "Hi, Dhwani here.", author="asha")
        assert second is not None and second["version"] == 2
        rows = await history(session, "greeting")
    assert [row["version"] for row in rows] == [2, 1]
    assert rows[1]["note"] == "shorter"
    assert rows[1]["author"] == "asha"


async def test_a_restart_reads_the_newest_version(db: MemoryDatabase) -> None:
    async with db.session() as session:
        await save_prompt(session, "system", "You are Dhwani. Be brief.")
    forget_cached()
    assert prompt_version("system") == 0
    async with db.session() as session:
        await load_prompts(session)
    assert prompt_text("system") == "You are Dhwani. Be brief."
    assert system_prompt(CATALOG).startswith("You are Dhwani. Be brief.")


async def test_an_empty_prompt_is_refused_and_nothing_is_stored(db: MemoryDatabase) -> None:
    async with db.session() as session:
        with pytest.raises(PromptError):
            await save_prompt(session, "system", "  ")
        assert await history(session) == []


async def test_a_call_in_progress_picks_up_a_saved_edit(db: MemoryDatabase) -> None:
    live = LiveCall(CATALOG, factory=db.factory)
    context = LLMContext(messages=[{"role": "system", "content": system_prompt(CATALOG)}])
    live.refresh_prompt(context)
    async with db.session() as session:
        await save_prompt(session, "system", "You are Dhwani. Say hello first.")
    live.refresh_prompt(context)
    first = context.messages[0]
    assert isinstance(first, dict)
    assert str(first["content"]).startswith("You are Dhwani. Say hello first.")
