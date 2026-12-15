"""Score a finished call from what was spoken and how long it took.

Quality grades stay empty. A judge has not scored the call.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import UTC, datetime

from cardagent.contracts.call_eval_schema import CallEval, Outcome
from cardagent.contracts.guardrail_flag_schema import Kind
from cardagent.contracts.turn_schema import Role, Turn
from cardagent.guardrails.checker import check_utterance
from cardagent.guardrails.speak import take_sentences
from cardagent.knowledge.catalog import extract_spoken_numbers

EVALUATOR_VERSION = "1.0.0"

_CHECKED = "Checked the spoken lines against the card and the rules. Quality was not judged."
_NO_TIME = "Reply time was not recorded on this call. " + _CHECKED

_DISCLOSURE_MARKS: dict[str, tuple[str, ...]] = {
    "annual_fee": ("annual fee",),
    "interest_rate": ("interest", "byaaj"),
    "kfs_mitc": ("key fact", "kfs", "mitc", "most important terms"),
}


@dataclass(frozen=True)
class SpokenTurn:
    """One stored turn, reduced to what the score needs."""

    index: int
    role: str
    text: str
    interrupted: bool = False
    voice_to_voice_ms: float | None = None
    llm_ttft_ms: float | None = None
    stt_final_ms: float | None = None
    tts_ttfb_ms: float | None = None


def spoken_turn(turn: Turn) -> SpokenTurn:
    """Read one stored turn. Assistant audio uses the words that were played."""
    metrics = turn.metrics
    text = turn.text
    if turn.role == Role.assistant and turn.spoken_text:
        text = turn.spoken_text
    return SpokenTurn(
        index=turn.index,
        role=turn.role.value,
        text=text,
        interrupted=turn.interrupted,
        voice_to_voice_ms=None if metrics is None else metrics.voice_to_voice_ms,
        llm_ttft_ms=None if metrics is None else metrics.llm_ttft_ms,
        stt_final_ms=None if metrics is None else metrics.stt_final_ms,
        tts_ttfb_ms=None if metrics is None else metrics.tts_ttfb_ms,
    )


def percentile(values: list[float], pct: float) -> float:
    """Linear percentile. An empty list is 0, which means nothing was timed."""
    ordered = sorted(values)
    if not ordered:
        return 0.0
    if len(ordered) == 1:
        return float(ordered[0])
    rank = (len(ordered) - 1) * (pct / 100)
    low = math.floor(rank)
    high = math.ceil(rank)
    if low == high:
        return float(ordered[low])
    weight = rank - low
    return float(ordered[low]) * (1 - weight) + float(ordered[high]) * weight


def score_call(
    *,
    call_id: str,
    card_id: str | None,
    outcome: str | None,
    turns: list[SpokenTurn],
    now: datetime | None = None,
) -> CallEval:
    """Reply time, figure check, and rule check for one finished call."""
    stamped = now if now is not None else datetime.now(UTC)
    voice = _numbers(turns, "voice_to_voice_ms")
    facts, violations = _check_lines(turns, card_id)
    if outcome == Outcome.lead_captured.value:
        violations.extend(_missing_disclosures(turns))
    rationale = _NO_TIME if not voice else _CHECKED
    return CallEval.model_validate(
        {
            "call_id": call_id,
            "evaluator_version": EVALUATOR_VERSION,
            "scores": {
                "needs_discovery": None,
                "recommendation_fit": None,
                "objection_handling": None,
                "clarity_brevity": None,
                "tone_empathy": None,
                "goal_progress": None,
                "language_match": None,
            },
            "fact_accuracy": facts,
            "compliance": {"passed": not violations, "violations": violations},
            "latency": {
                "v2v_p50": percentile(voice, 50),
                "v2v_p95": percentile(voice, 95),
                "llm_ttft_p50": percentile(_numbers(turns, "llm_ttft_ms"), 50),
                "stt_p50": percentile(_numbers(turns, "stt_final_ms"), 50),
                "tts_ttfb_p50": percentile(_numbers(turns, "tts_ttfb_ms"), 50),
            },
            "interruptions": {
                "count": sum(1 for turn in turns if turn.role == "assistant" and turn.interrupted),
                "false_barge_ins": _false_barge_ins(turns),
            },
            "outcome": _outcome(outcome),
            "judge_rationale": rationale,
            "created_at": stamped,
        }
    )


def _numbers(turns: list[SpokenTurn], name: str) -> list[float]:
    found: list[float] = []
    for turn in turns:
        value = getattr(turn, name)
        if isinstance(value, int | float) and not isinstance(value, bool):
            found.append(float(value))
    return found


def _sentences(text: str) -> list[str]:
    ready, rest = take_sentences(text)
    tail = rest.strip()
    if tail:
        ready.append(tail)
    return ready


def _check_lines(
    turns: list[SpokenTurn],
    card_id: str | None,
) -> tuple[dict[str, object], list[dict[str, object]]]:
    claims_total = 0
    claims_correct = 0
    mismatches: list[dict[str, object]] = []
    violations: list[dict[str, object]] = []
    for turn in turns:
        if turn.role != "assistant" or not turn.text.strip():
            continue
        for sentence in _sentences(turn.text):
            flags = check_utterance(sentence, card_id=card_id, from_agent=True)
            fact = next((flag for flag in flags if flag.kind == Kind.fact_mismatch), None)
            if card_id is not None and (extract_spoken_numbers(sentence) or fact is not None):
                claims_total += 1
                if fact is None:
                    claims_correct += 1
                else:
                    mismatches.append(
                        {
                            "turn_index": turn.index,
                            "claim": sentence,
                            "expected": fact.detail,
                            "source": "deterministic",
                        }
                    )
            for flag in flags:
                violations.append(
                    {
                        "rule_id": flag.rule_id,
                        "turn_index": turn.index,
                        "detail": flag.detail,
                    }
                )
    return (
        {
            "claims_total": claims_total,
            "claims_correct": claims_correct,
            "mismatches": mismatches,
        },
        violations,
    )


def _missing_disclosures(turns: list[SpokenTurn]) -> list[dict[str, object]]:
    spoken = "\n".join(turn.text for turn in turns if turn.role == "assistant")
    folded = spoken.casefold()
    index = 0
    for turn in turns:
        if turn.role == "assistant":
            index = turn.index
    missing: list[dict[str, object]] = []
    for name, marks in _DISCLOSURE_MARKS.items():
        if any(_mark_in(folded, mark) for mark in marks):
            continue
        missing.append(
            {
                "rule_id": f"disclosure.{name}",
                "turn_index": index,
                "detail": f"{name} was not spoken before the lead.",
            }
        )
    return missing


def _mark_in(text: str, mark: str) -> bool:
    if " " in mark:
        return mark in text
    return re.search(rf"\b{re.escape(mark)}\b", text) is not None


def _false_barge_ins(turns: list[SpokenTurn]) -> int:
    count = 0
    for index, turn in enumerate(turns):
        if turn.role != "assistant" or not turn.interrupted:
            continue
        if index + 1 >= len(turns):
            continue
        nxt = turns[index + 1]
        if nxt.role == "user" and len(nxt.text.split()) <= 2:
            count += 1
    return count


def _outcome(value: str | None) -> str:
    if value is None:
        return Outcome.info_only.value
    try:
        return Outcome(value).value
    except ValueError:
        return Outcome.info_only.value
