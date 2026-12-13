"""The analytics read stays quiet when the call notes are down."""

from __future__ import annotations

from fastapi.testclient import TestClient

from cardagent.api.analytics import _reply
from cardagent.app import create_app

CALL = "01936b8e-8a10-7e21-9c4d-5e6f708192a3"


async def _down():
    return None


def test_calls_stay_empty_when_notes_are_down() -> None:
    client = TestClient(create_app(analytics_factory=_down))

    listed = client.get("/api/analytics/calls")
    detail = client.get(f"/api/analytics/calls/{CALL}")
    missing = client.get("/api/analytics/calls/not-a-call")

    assert listed.status_code == 200
    assert listed.json() == {"available": False, "calls": []}
    assert detail.status_code == 200
    assert detail.json() == {"available": False, "call": None}
    assert missing.status_code == 404


def test_an_unrecorded_reply_time_is_left_blank() -> None:
    reply = _reply(
        {
            "judge_rationale": "Reply time was not recorded.",
            "latency": {"v2v_p50": 0, "v2v_p95": 0},
        }
    )

    assert reply["recorded"] is False
    assert reply["p50_ms"] is None
