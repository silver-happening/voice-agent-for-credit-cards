"""The editable prompts: limits, the diff for the change log, and who may save."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from cardagent.app import create_app
from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.prompts import (
    DEFAULT_GREETING,
    PromptError,
    check_body,
    default_system_prompt,
    diff_lines,
    forget_cached,
    prompt_text,
    render_greeting,
)
from cardagent.pipeline.builder import greeting_text, system_prompt


@pytest.fixture(autouse=True)
def _clean() -> None:
    forget_cached()


def test_the_defaults_are_the_live_text_until_something_is_saved() -> None:
    assert prompt_text("system") == default_system_prompt()
    assert greeting_text() == render_greeting(DEFAULT_GREETING)
    assert system_prompt(load_catalog()).startswith("You are Dhwani")


def test_the_default_prompt_is_one_text_with_rules_and_figures() -> None:
    text = system_prompt(load_catalog())
    assert text.startswith("You are Dhwani")
    assert "Never invent a fee" in text
    assert "Millennia" in text


def test_bad_text_is_refused() -> None:
    for key, body in [
        ("system", "   "),
        ("system", "x" * 21000),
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


def test_the_greeting_uses_a_first_name_and_drops_the_slot_without_one() -> None:
    assert greeting_text("Ada Sharma").startswith("Hello Ada, main Dhwani")
    for missing in (None, "", "   ", "1234", "x" * 50):
        assert greeting_text(missing).startswith("Hello, main Dhwani")
    assert render_greeting("Namaste {name}, Dhwani bol rahi hoon.", None) == (
        "Namaste, Dhwani bol rahi hoon."
    )
    assert render_greeting("Hello, Dhwani here.", "Ada") == "Hello, Dhwani here."


def test_the_greeting_allows_only_the_name_slot() -> None:
    assert check_body("greeting", "Hello {name}, Dhwani here?") == "Hello {name}, Dhwani here?"
    for bad in ("Hello {nam}?", "Hello {name} }", "Hello {0}?"):
        with pytest.raises(PromptError):
            check_body("greeting", bad)
