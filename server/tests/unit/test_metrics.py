"""Totals for the analytics page."""

from __future__ import annotations

from fastapi.testclient import TestClient

from cardagent.api.metrics import (
    CallFacts,
    build_summary,
    classify,
    drop_bucket,
    load_pricing,
    percentile,
)
from cardagent.app import create_app


def _call(outcome=None, reason="user_hangup", seconds=60.0, said="", turns=None) -> CallFacts:
    return CallFacts(outcome, reason, seconds, said, turns or [])


def test_percentile_picks_the_slow_end() -> None:
    values = [float(n) for n in range(1, 11)]
    assert percentile(values, 50) == 5.5
    assert round(percentile(values, 90) or 0, 2) == 9.1
    assert percentile([], 90) is None


def test_how_a_call_is_classified() -> None:
    assert classify(_call("lead_captured")) == "lead_captured"
    assert classify(_call("callback_scheduled", reason="agent_end")) == "callback_scheduled"
    assert classify(_call(said="Nahi, mujhe interested nahi hoon")) == "not_interested"
    assert classify(_call(said="please stop")) == "not_interested"
    assert classify(_call(reason="agent_end", said="thanks")) == "info_only"
    assert classify(_call("info_only")) == "info_only"
    assert classify(_call(reason="user_hangup")) == "dropped"
    assert classify(_call(reason="idle")) == "dropped"
    assert classify(_call(reason="error")) == "dropped"


def test_drop_buckets() -> None:
    assert [drop_bucket(s) for s in (2, 5, 5.1, 30, 31)] == [
        "within_5s",
        "within_5s",
        "within_30s",
        "within_30s",
        "over_30s",
    ]


def test_summary_numbers() -> None:
    turns = [
        {
            "voice_to_voice_ms": 800,
            "llm_ttft_ms": 300,
            "llm_input_tokens": 1_000_000,
            "llm_output_tokens": 100_000,
            "tts_chars": 10_000,
        }
    ]
    calls = [
        _call("lead_captured", "agent_end", 120, turns=turns),
        _call(seconds=3),
        _call(seconds=20),
        _call(seconds=90),
    ]
    summary = build_summary(calls, load_pricing())

    assert summary["latency"]["replies"] == 1
    assert summary["latency"]["p90_ms"] == 800
    stages = {s["key"]: s["p90_ms"] for s in summary["latency"]["stages"]}
    assert stages["llm_ttft_ms"] == 300 and stages["stt_final_ms"] is None

    outcomes = summary["outcomes"]
    assert outcomes["completed"]["total"] == 1
    assert outcomes["dropped"] == {"total": 3, "within_5s": 1, "within_30s": 1, "over_30s": 1}

    pricing = load_pricing()
    llm = pricing["llm"]
    expected_llm = llm["input_per_million_tokens"] + 0.1 * llm["output_per_million_tokens"]
    models = {m["key"]: m for m in summary["cost"]["models"]}
    assert round(models["llm"]["total"], 4) == round(expected_llm, 4)
    assert round(models["tts"]["total"], 4) == round(pricing["tts"]["per_10k_characters"], 4)
    assert round(summary["cost"]["per_call"] * 4, 4) == round(
        sum(m["total"] for m in summary["cost"]["models"]), 4
    )


async def _down():
    return None


def test_summary_is_unavailable_when_notes_are_down() -> None:
    client = TestClient(create_app(analytics_factory=_down))
    assert client.get("/api/analytics/summary").json() == {"available": False}


def test_the_ending_is_stored_as_an_outcome() -> None:
    from cardagent.evals.outcome import final_outcome

    assert final_outcome(None, "user_hangup", "") == "dropped"
    assert final_outcome(None, "agent_end", "no thanks") == "not_interested"
    assert final_outcome("callback_scheduled", "agent_end", "stop") == "callback_scheduled"
    assert final_outcome(None, "agent_end", "ok bye") == "info_only"


def _graded(**grades) -> CallFacts:
    base = {
        "needs_discovery": None,
        "recommendation_fit": 4,
        "objection_handling": None,
        "clarity_brevity": 4,
        "tone_empathy": 4,
        "goal_progress": 4,
        "language_match": 4,
    }
    turns = grades.pop("turns", [])
    call = _call(turns=turns)
    call.grades = {**base, **grades}
    return call


def test_quality_averages_skip_not_applicable_and_ungraded_calls() -> None:
    from cardagent.api.metrics import quality_summary

    calls = [
        _graded(recommendation_fit=5, needs_discovery=3),
        _graded(recommendation_fit=2),
        _call(),  # never graded: not counted
    ]
    quality = quality_summary(calls)
    rows = {row["key"]: row for row in quality["grades"]}
    assert quality["judged"] == 2
    assert rows["recommendation_fit"]["average"] == 3.5
    assert rows["needs_discovery"]["average"] == 3.0
    assert rows["needs_discovery"]["count"] == 1
    assert rows["objection_handling"]["average"] is None


def test_quality_counts_acceptable_calls() -> None:
    from cardagent.api.metrics import quality_summary

    calls = [
        _graded(),
        _graded(tone_empathy=1, goal_progress=1),  # two 1s
        _graded(turns=[{"voice_to_voice_ms": 3500}]),  # slow reply
    ]
    assert quality_summary(calls)["acceptable"] == {"yes": 1, "no": 2}
    assert quality_summary([_call()]) == {
        "judged": 0,
        "overall": None,
        "acceptable": {"yes": 0, "no": 0},
        "grades": quality_summary([_call()])["grades"],
    }


def test_overall_is_the_mean_of_per_call_means() -> None:
    from cardagent.api.metrics import overall_grade, quality_summary

    # call 1 mean = (4+4+4+4+4)/5 = 4.0 ; call 2 mean = (2+4+4+4+4)/5 = 3.6 -> overall 3.8
    quality = quality_summary([_graded(), _graded(recommendation_fit=2)])
    assert quality["overall"] == 3.8
    assert overall_grade(_graded().grades) == 4.0
    assert overall_grade({"tone_empathy": None}) is None
    assert quality_summary([_call()])["overall"] is None
