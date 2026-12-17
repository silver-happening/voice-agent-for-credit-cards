"""search_faqs answers general questions from the same 20 FAQs the sidebar shows."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from cardagent.contracts.call_schema import StageReached
from cardagent.conversation import allowed_tools, task_message
from cardagent.conversation.flow import initial_state
from cardagent.knowledge.catalog import load_catalog, repo_root
from cardagent.memory.prompts import default_system_prompt
from cardagent.pipeline.live import LiveCall
from cardagent.tools.faqs import load_faqs, search_faqs


def _ids(query: str, limit: int = 4) -> list[str]:
    result = search_faqs(query, limit)
    assert result["ok"] is True
    return [item["id"] for item in result["data"]["faqs"]]


def test_the_list_is_the_twenty_sidebar_faqs() -> None:
    faqs = load_faqs()
    assert len(faqs) == 20
    assert len({faq.id for faq in faqs}) == 20


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("how long does approval take", "approval-time"),
        ("which documents do I need", "documents"),
        ("is there an interest free period", "interest-free"),
        ("I lost my card", "lost-card"),
        ("should I share my OTP", "never-otp"),
        ("can I get a second card", "second-card"),
        ("lounge access", "lounge"),
        ("minimum credit score", "min-score"),
    ],
)
def test_the_right_faq_is_ranked_first(query: str, expected: str) -> None:
    assert _ids(query)[0] == expected


def test_the_same_question_always_gives_the_same_order() -> None:
    assert _ids("late payment fee") == _ids("late payment fee")


def test_a_chat_line_with_no_topic_returns_nothing() -> None:
    assert _ids("hello there") == []


def test_results_carry_the_sidebar_wording_word_for_word() -> None:
    faq = next(f for f in load_faqs() if f.id == "interest-free")
    hit = search_faqs("interest free period", 1)["data"]["faqs"][0]
    assert hit["answer"] == faq.answer
    assert hit["question"] == faq.question


def test_limit_is_honoured_and_checked() -> None:
    assert len(_ids("interest", 2)) <= 2
    bad_limits: list[object] = [0, 6, "3", True]
    for bad in bad_limits:
        assert search_faqs("interest", bad)["error"]["code"] == "invalid_limit"
    bad_queries: list[object] = ["", "  ", None, 5]
    for bad in bad_queries:
        assert search_faqs(bad)["error"]["code"] == "invalid_query"


def test_the_tool_is_offered_in_every_stage_except_wrap_up() -> None:
    for stage in StageReached:
        assert (stage is not StageReached.wrap_up) is ("search_faqs" in allowed_tools(stage)), stage


def test_the_system_prompt_says_when_to_call_it_and_stage_text_does_not_repeat_it() -> None:
    assert "- search_faqs:" in default_system_prompt(load_catalog())
    for stage in StageReached:
        assert "search_faqs" not in task_message(replace(initial_state(), stage=stage)), stage


async def test_the_live_call_answers_through_the_tool() -> None:
    call = LiveCall(load_catalog(), use_database=False)
    names = {schema.name for schema in call.tool_schemas()}
    assert "search_faqs" in names
    result = await call.dispatch("search_faqs", {"query": "what if I lose my card"})
    assert result["ok"] is True
    assert result["data"]["faqs"][0]["id"] == "lost-card"
    missing = await call.dispatch("search_faqs", {})
    assert missing["error"]["code"] == "invalid_query"


def test_the_json_matches_the_sidebar_file() -> None:
    """data/faq/customer-faqs.json is exported from web/components/shell/faqs.ts."""
    root = repo_root()
    source = (root / "web/components/shell/faqs.ts").read_text(encoding="utf-8")
    exported = json.loads((root / "data/faq/customer-faqs.json").read_text(encoding="utf-8"))
    ids = re.findall(r'^\s+id: "([^"]+)",', source, re.M)
    assert [item["id"] for item in exported["faqs"]] == ids
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed; the web test covers this")
    check = subprocess.run(
        [node, str(Path(root / "scripts/export_faqs.mjs")), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert check.returncode == 0, check.stderr
