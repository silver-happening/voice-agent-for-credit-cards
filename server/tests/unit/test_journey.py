from __future__ import annotations

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any

from cardagent.api.analytics import build_journey

START = datetime(2026, 12, 1, 10, 0, 0, tzinfo=UTC)


def event(seconds: float, kind: str, **payload: Any) -> Any:
    return SimpleNamespace(event_type=kind, ts=START + timedelta(seconds=seconds), payload=payload)


def test_the_journey_lists_speech_stages_tools_and_lookups_in_order() -> None:
    events = [
        event(9, "tool.called", name="recommend_cards", arguments={"spend": 1}),
        event(9.5, "tool.result", name="recommend_cards", ok=True, data={"cards": []}),
        event(1, "utterance", role="assistant", text="Hello", interrupted=False),
        event(5, "utterance", role="user", text="Hi", interrupted=False),
        event(6, "stage.changed", stage="discovery", previous="greeting", by="server"),
        event(7, "retrieval.done", chunk_ids=["a"], latency_ms=12.0),
        event(8, "turn.metrics", index=1),
        event(10, "guardrail.triggered", rule_id="fact.catalog", severity="warn", action="steer"),
    ]
    journey = build_journey(START, [], events)

    assert [item["kind"] for item in journey] == [
        "said",
        "said",
        "stage",
        "lookup",
        "tool",
        "rule",
    ]
    assert [item["at_ms"] for item in journey] == sorted(item["at_ms"] for item in journey)
    tool = journey[4]
    assert tool["name"] == "recommend_cards"
    assert tool["ok"] is True
    assert journey[2]["by"] == "server"


def test_a_failed_tool_keeps_its_error_code() -> None:
    events = [
        event(2, "tool.called", name="capture_lead", arguments={}),
        event(
            3,
            "tool.result",
            name="capture_lead",
            ok=False,
            error={"code": "consent_missing", "message_for_agent": "x"},
        ),
    ]
    (item,) = build_journey(START, [], events)
    assert item["ok"] is False
    assert item["error"] == "consent_missing"
