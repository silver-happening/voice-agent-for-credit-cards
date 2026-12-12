"""A finished call records reply time, figure checks, and rule checks."""

from __future__ import annotations

from datetime import UTC, datetime

from cardagent.evals.score import SpokenTurn, percentile, score_call

CALL = "01936b8e-8a10-7e21-9c4d-5e6f708192a3"
WHEN = datetime(2026, 12, 13, tzinfo=UTC)


def _assistant(text: str, *, index: int = 0, **metrics: float) -> SpokenTurn:
    return SpokenTurn(index=index, role="assistant", text=text, **metrics)


def test_percentiles_use_the_sorted_samples() -> None:
    assert percentile([700], 50) == 700
    assert percentile([700], 95) == 700
    assert percentile([100, 300], 50) == 200
    assert percentile([], 50) == 0


def test_a_wrong_fee_fails_the_figure_check_and_the_rules() -> None:
    scored = score_call(
        call_id=CALL,
        card_id="hdfc-millennia",
        outcome=None,
        turns=[
            _assistant(
                "The Millennia annual fee is ₹99999.",
                voice_to_voice_ms=700,
                llm_ttft_ms=180,
                stt_final_ms=250,
                tts_ttfb_ms=90,
            )
        ],
        now=WHEN,
    )
    assert scored.fact_accuracy.claims_total == 1
    assert scored.fact_accuracy.claims_correct == 0
    assert scored.fact_accuracy.mismatches[0].claim.startswith("The Millennia")
    assert scored.compliance.passed is False
    assert scored.latency.v2v_p50 == 700
    assert scored.latency.v2v_p95 == 700
    assert scored.latency.llm_ttft_p50 == 180
    assert scored.scores.recommendation_fit is None
    assert scored.scores.clarity_brevity is None
    assert "Quality was not judged" in scored.judge_rationale
    assert scored.outcome.value == "info_only"


def test_a_published_fee_passes() -> None:
    scored = score_call(
        call_id=CALL,
        card_id="hdfc-millennia",
        outcome=None,
        turns=[_assistant("The Millennia annual fee is ₹1000.")],
        now=WHEN,
    )
    assert scored.fact_accuracy.claims_total == 1
    assert scored.fact_accuracy.claims_correct == 1
    assert scored.compliance.passed is True
    assert "not recorded" in scored.judge_rationale


def test_a_guarantee_breaks_the_rules() -> None:
    scored = score_call(
        call_id=CALL,
        card_id="hdfc-millennia",
        outcome=None,
        turns=[_assistant("This card has guaranteed approval.")],
        now=WHEN,
    )
    assert scored.compliance.passed is False
    assert scored.compliance.violations[0].rule_id == "prohibited.phrase"


def test_a_lead_without_the_interest_rate_is_recorded() -> None:
    scored = score_call(
        call_id=CALL,
        card_id="hdfc-millennia",
        outcome="lead_captured",
        turns=[
            _assistant("The Millennia annual fee is ₹1000. The key fact statement will be shared.")
        ],
        now=WHEN,
    )
    missing = [item.rule_id for item in scored.compliance.violations]
    assert "disclosure.interest_rate" in missing
    assert "disclosure.annual_fee" not in missing
    assert "disclosure.kfs_mitc" not in missing
    assert scored.outcome.value == "lead_captured"


def test_a_short_reply_after_an_interruption_is_a_false_barge_in() -> None:
    scored = score_call(
        call_id=CALL,
        card_id=None,
        outcome=None,
        turns=[
            SpokenTurn(index=0, role="assistant", text="The annual fee is", interrupted=True),
            SpokenTurn(index=1, role="user", text="haan"),
        ],
        now=WHEN,
    )
    assert scored.interruptions.count == 1
    assert scored.interruptions.false_barge_ins == 1
