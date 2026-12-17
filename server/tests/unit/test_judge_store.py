"""store_score keeps the plain score when the judge is off or fails, and upgrades it when not."""

import json
from types import SimpleNamespace

import httpx
import pytest

from cardagent.evals import store
from cardagent.evals.judge import JudgeConfig
from cardagent.evals.score import SpokenTurn

CALL_ID = "01936b8e-8a10-7e21-9c4d-5e6f708192a3"
GOOD = {
    "needs_discovery": None,
    "recommendation_fit": 5,
    "objection_handling": None,
    "clarity_brevity": 4,
    "tone_empathy": 5,
    "goal_progress": 4,
    "language_match": 5,
    "rationale": "Fine.",
}
DIALOGUE = [
    SpokenTurn(index=0, role="user", text="What is the Millennia annual fee?"),
    SpokenTurn(index=1, role="assistant", text="The Millennia annual fee is ₹1000."),
]


class FakeSession:
    def __init__(self, log):
        self.log = log

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def get(self, model, key):
        return SimpleNamespace(eval_status="pending")

    async def commit(self):
        self.log.append("commit")


@pytest.fixture
def writes(monkeypatch):
    saved = []

    class Calls:
        def __init__(self, session):
            pass

        async def turns(self, call_id):
            return DIALOGUE

    class Evals:
        def __init__(self, session):
            pass

        async def upsert(self, evaluation):
            saved.append(evaluation)

    monkeypatch.setattr(store, "CallRepo", Calls)
    monkeypatch.setattr(store, "EvalRepo", Evals)
    monkeypatch.setattr(store, "spoken_turn", lambda turn: turn)

    async def dialogue(session, call_id):
        return DIALOGUE

    monkeypatch.setattr(store, "_load_dialogue", dialogue)
    return saved


def _run(writes, **kw):
    import asyncio

    log = []
    asyncio.run(
        store.store_score(
            lambda: FakeSession(log),
            call_id=CALL_ID,
            card_id="hdfc-millennia",
            outcome="info_only",
            **kw,
        )
    )
    return log


def _client(handler):
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def _ok(request):
    body = {"choices": [{"message": {"content": json.dumps(GOOD)}}]}
    return httpx.Response(200, json=body)


def test_no_judge_stores_the_plain_score_once(writes):
    _run(writes, judge=None)
    assert len(writes) == 1
    assert writes[0].scores.model_dump()["clarity_brevity"] is None


def test_judge_upgrades_the_stored_score(writes):
    _run(writes, judge=JudgeConfig(api_key="k"), client=_client(_ok))
    assert len(writes) == 2
    assert writes[1].scores.model_dump()["clarity_brevity"] == 4
    assert writes[1].evaluator_version.endswith("+judge")


def test_judge_http_failure_keeps_the_plain_score(writes):
    _run(writes, judge=JudgeConfig(api_key="k"), client=_client(lambda r: httpx.Response(500)))
    assert len(writes) == 1


def test_a_call_with_no_caller_is_not_judged(writes, monkeypatch):
    async def only_agent(session, call_id):
        return DIALOGUE[1:]

    monkeypatch.setattr(store, "_load_dialogue", only_agent)
    _run(writes, judge=JudgeConfig(api_key="k"), client=_client(_ok))
    assert len(writes) == 1


@pytest.mark.parametrize("value", ["0", "false", "OFF"])
def test_judge_can_be_switched_off(monkeypatch, value):
    monkeypatch.setenv("SARVAM_API_KEY", "k")
    monkeypatch.setenv("JUDGE_ENABLED", value)
    assert store.judge_config() is None
    monkeypatch.setenv("JUDGE_ENABLED", "1")
    assert store.judge_config() is not None


def test_figures_are_checked_on_the_agent_lines_not_the_caller_timing_rows(writes, monkeypatch):
    # The turns table stores the caller's words under role=assistant. A wrong figure there
    # must not count, and the agent's correct line must be the one that is checked.
    timing_row = SpokenTurn(
        index=0,
        role="assistant",
        text="the annual fee is 99999",
        voice_to_voice_ms=700,
    )

    class Calls:
        def __init__(self, session):
            pass

        async def turns(self, call_id):
            return [timing_row]

    monkeypatch.setattr(store, "CallRepo", Calls)
    _run(writes, judge=None)
    scored = writes[0]
    assert scored.fact_accuracy.claims_total == 1
    assert scored.fact_accuracy.claims_correct == 1
    assert scored.compliance.passed
    assert scored.latency.v2v_p50 == 700


def test_a_wrong_agent_line_is_caught(writes, monkeypatch):
    async def wrong(session, call_id):
        return [
            SpokenTurn(index=0, role="user", text="What is the fee?"),
            SpokenTurn(index=1, role="assistant", text="The Millennia annual fee is ₹99999."),
        ]

    monkeypatch.setattr(store, "_load_dialogue", wrong)
    _run(writes, judge=None)
    assert writes[0].fact_accuracy.claims_correct == 0
    assert not writes[0].compliance.passed


def test_without_stored_lines_the_rows_are_scored_as_before(writes, monkeypatch):
    async def none(session, call_id):
        return []

    monkeypatch.setattr(store, "_load_dialogue", none)
    _run(writes, judge=None)
    assert writes[0].fact_accuracy.claims_total == 1
