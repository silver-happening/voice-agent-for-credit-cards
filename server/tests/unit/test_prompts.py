"""The editable prompts: limits, the diff for the change log, and who may save."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from cardagent.app import create_app
from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.prompts import (
    DEFAULT_GREETING,
    DEFAULT_INTRO,
    PromptError,
    check_body,
    diff_lines,
    forget_cached,
    prompt_text,
)
from cardagent.pipeline.builder import greeting_text, system_prompt


@pytest.fixture(autouse=True)
def _clean() -> None:
    forget_cached()


def test_the_defaults_are_the_live_text_until_something_is_saved() -> None:
    assert prompt_text("intro") == DEFAULT_INTRO
    assert greeting_text() == DEFAULT_GREETING
    assert system_prompt(load_catalog()).startswith("You are Dhwani")


def test_bad_text_is_refused() -> None:
    for key, body in [
        ("intro", "   "),
        ("intro", "x" * 7000),
        ("greeting", "Hello.\nHow are you?"),
        ("nope", "text"),
    ]:
        with pytest.raises(PromptError):
            check_body(key, body)
    assert check_body("greeting", "  Hello, kaise hain?  ") == "Hello, kaise hain?"


def test_the_diff_lists_only_changed_sentences() -> None:
    before = "You are Dhwani. Be brief. Never invent a fee."
    after = "You are Dhwani. Be very brief. Never invent a fee."
    assert diff_lines(before, after) == [
        {"op": "-", "text": "Be brief."},
        {"op": "+", "text": "Be very brief."},
    ]


def test_saving_needs_no_token() -> None:
    client = TestClient(create_app())
    # No database in this test, so a save gets as far as the database check.
    response = client.put("/api/prompts/greeting", json={"body": "Hello?"})
    assert response.status_code == 503
