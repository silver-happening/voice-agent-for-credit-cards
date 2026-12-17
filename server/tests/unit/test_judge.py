import asyncio
import json

import httpx
import pytest

from cardagent.evals.judge import (
    JudgeConfig,
    JudgeError,
    apply_verdict,
    assess_acceptable,
    config_from_env,
    judge_call,
    parse_verdict,
)
from cardagent.evals.score import SpokenTurn, score_call

CALL_ID = "01936b8e-8a10-7e21-9c4d-5e6f708192a3"
GOOD = {
    "needs_discovery": None,
    "recommendation_fit": 5,
    "objection_handling": None,
    "clarity_brevity": 4,
    "tone_empathy": 5,
    "goal_progress": 4,
    "language_match": 5,
    "rationale": "Short and correct.",
}
TURNS = [
    SpokenTurn(index=0, role="user", text="What is the Millennia annual fee?"),
    SpokenTurn(index=1, role="assistant", text="The Millennia annual fee is ₹1000."),
]


def test_parse_accepts_fenced_json_and_think_block():
    raw = "<think>hmm</think>\n```json\n" + json.dumps(GOOD) + "\n```"
    verdict = parse_verdict(raw)
    assert verdict.scores["recommendation_fit"] == 5
    assert verdict.scores["needs_discovery"] is None
    assert verdict.rationale == "Short and correct."


def test_parse_accepts_null_recommendation_fit_when_no_card_was_suggested():
    verdict = parse_verdict(json.dumps({**GOOD, "recommendation_fit": None}))
    assert verdict.scores["recommendation_fit"] is None


@pytest.mark.parametrize(
    "patch",
    [
        {"clarity_brevity": 0},
        {"clarity_brevity": 6},
        {"clarity_brevity": 3.5},
        {"clarity_brevity": True},
        {"clarity_brevity": None},
        {"rationale": ""},
    ],
)
def test_parse_rejects_bad_values(patch):
    with pytest.raises(JudgeError):
        parse_verdict(json.dumps({**GOOD, **patch}))


def test_parse_rejects_non_json():
    with pytest.raises(JudgeError):
        parse_verdict("sorry, I cannot")


def test_config_needs_a_key_and_prefers_judge_vars():
    with pytest.raises(JudgeError):
        config_from_env({})
    assert config_from_env({"SARVAM_API_KEY": "a"}).api_key == "a"
    cfg = config_from_env({"SARVAM_API_KEY": "a", "JUDGE_API_KEY": "b", "JUDGE_MODEL": "m"})
    assert (cfg.api_key, cfg.model) == ("b", "m")


def _client(replies: list[httpx.Response]) -> httpx.AsyncClient:
    calls = iter(replies)
    return httpx.AsyncClient(transport=httpx.MockTransport(lambda request: next(calls)))


def _ok(content: str) -> httpx.Response:
    return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})


def _judge(client: httpx.AsyncClient):
    return judge_call(
        client,
        JudgeConfig(api_key="k"),
        call_id=CALL_ID,
        card_id="hdfc-millennia",
        outcome="info_only",
        turns=TURNS,
    )


def test_judge_call_fills_scores_and_keeps_deterministic_parts():
    async def go():
        async with _client([_ok(json.dumps(GOOD))]) as client:
            return await _judge(client)

    done = asyncio.run(go())
    base = score_call(call_id=CALL_ID, card_id="hdfc-millennia", outcome="info_only", turns=TURNS)
    assert done.scores.model_dump()["recommendation_fit"] == 5
    assert done.scores.needs_discovery is None
    assert done.fact_accuracy == base.fact_accuracy
    assert done.compliance == base.compliance
    assert done.evaluator_version == "1.0.0+judge"
    assert done.judge_rationale.startswith("Short and correct.")


def test_one_bad_reply_is_retried_then_a_second_one_raises():
    async def retried():
        async with _client([_ok("nope"), _ok(json.dumps(GOOD))]) as client:
            return await _judge(client)

    assert asyncio.run(retried()).scores.model_dump()["goal_progress"] == 4

    async def failed():
        async with _client([_ok("nope"), _ok("still nope")]) as client:
            return await _judge(client)

    with pytest.raises(JudgeError):
        asyncio.run(failed())


def test_http_error_raises():
    async def go():
        async with _client([httpx.Response(500)]) as client:
            return await _judge(client)

    with pytest.raises(JudgeError, match="500"):
        asyncio.run(go())


def test_apply_verdict_without_judge_leaves_nothing_half_set():
    base = score_call(call_id=CALL_ID, card_id=None, outcome=None, turns=TURNS)
    verdict = parse_verdict(json.dumps(GOOD))
    assert all(
        v is not None
        for k, v in apply_verdict(base, verdict).scores.model_dump().items()
        if k not in ("needs_discovery", "objection_handling")
    )


def _grades(**over):
    base = {
        "needs_discovery": None,
        "recommendation_fit": 4,
        "objection_handling": None,
        "clarity_brevity": 4,
        "tone_empathy": 4,
        "goal_progress": 4,
        "language_match": 4,
    }
    return {**base, **over}


def _timed(*ms):
    return [
        SpokenTurn(index=i, role="assistant", text="x", voice_to_voice_ms=v)
        for i, v in enumerate(ms)
    ]


def test_acceptable_when_nothing_trips():
    ok, why = assess_acceptable(_grades(), _timed(900, 3000))
    assert ok and why == []


def test_latency_over_three_seconds_fails_but_missing_latency_does_not():
    ok, why = assess_acceptable(_grades(), _timed(900, 3001))
    assert not ok and "turn 1" in why[0]
    assert assess_acceptable(_grades(), TURNS)[0]


def test_zero_score_fails():
    assert not assess_acceptable(_grades(tone_empathy=0), [])[0]


def test_two_ones_fail_one_does_not():
    assert assess_acceptable(_grades(tone_empathy=1), [])[0]
    assert not assess_acceptable(_grades(tone_empathy=1, goal_progress=1), [])[0]


def test_three_twos_fail_two_do_not():
    assert assess_acceptable(_grades(tone_empathy=2, goal_progress=2), [])[0]
    ok, why = assess_acceptable(_grades(tone_empathy=2, goal_progress=2, language_match=2), [])
    assert not ok and "3 scores are 2" in why[0]


def test_not_applicable_scores_are_ignored_and_reasons_stack():
    ok, why = assess_acceptable(_grades(clarity_brevity=1, tone_empathy=1), _timed(4000))
    assert not ok and len(why) == 2
