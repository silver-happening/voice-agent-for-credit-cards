"""Totals for the analytics page: reply time, how calls ended, and what they cost.

Everything here is worked out when the page asks, from what each call stored.
The rate card for cost is ``data/catalog/pricing.yaml``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from cardagent.evals.outcome import final_outcome
from cardagent.knowledge.catalog import repo_root

# How a reply is split into stages. The first entry is the whole wait.
STAGES: tuple[tuple[str, str], ...] = (
    ("eou_ms", "Deciding the caller finished"),
    ("stt_final_ms", "Speech to text"),
    ("retrieval_ms", "Card notes lookup"),
    ("llm_ttft_ms", "Model first word"),
    ("guard_ms", "Rule check"),
    ("tts_ttfb_ms", "Text to speech"),
)

DROP_BUCKETS: tuple[tuple[str, float], ...] = (
    ("within_5s", 5.0),
    ("within_30s", 30.0),
)

COMPLETED = {
    "lead_captured": "Application lead saved",
    "callback_scheduled": "Callback booked",
    "not_interested": "Not interested",
    "info_only": "Information only",
}


@dataclass
class CallFacts:
    """What one finished call stored, reduced to what the totals need."""

    outcome: str | None
    end_reason: str | None
    duration_s: float
    last_caller_line: str = ""
    turns: list[dict[str, Any]] = field(default_factory=list)


def percentile(values: list[float], pct: float) -> float | None:
    """Linear percentile. ``None`` when nothing was timed."""
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = (len(ordered) - 1) * (pct / 100)
    low, high = math.floor(rank), math.ceil(rank)
    if low == high:
        return ordered[low]
    return ordered[low] * (high - rank) + ordered[high] * (rank - low)


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value)


def classify(call: CallFacts) -> str:
    """One of the completed outcomes, or ``dropped``. See ``final_outcome``."""
    return final_outcome(call.outcome, call.end_reason, call.last_caller_line)


def drop_bucket(duration_s: float) -> str:
    for name, limit in DROP_BUCKETS:
        if duration_s <= limit:
            return name
    return "over_30s"


def latency_summary(calls: list[CallFacts]) -> dict[str, Any]:
    """p50 and p90 of the wait for first audio, and p90 of each stage."""
    waits: list[float] = []
    per_stage: dict[str, list[float]] = {key: [] for key, _ in STAGES}
    for call in calls:
        for metrics in call.turns:
            wait = _number(metrics.get("voice_to_voice_ms"))
            if wait is not None:
                waits.append(wait)
            for key, _ in STAGES:
                value = _number(metrics.get(key))
                if value is not None:
                    per_stage[key].append(value)
    return {
        "replies": len(waits),
        "p50_ms": percentile(waits, 50),
        "p90_ms": percentile(waits, 90),
        "stages": [
            {"key": key, "label": label, "p90_ms": percentile(per_stage[key], 90)}
            for key, label in STAGES
        ],
    }


def outcome_summary(calls: list[CallFacts]) -> dict[str, Any]:
    kinds = [classify(call) for call in calls]
    completed = {key: kinds.count(key) for key in COMPLETED}
    done = sum(completed.values())
    dropped = [call for call, kind in zip(calls, kinds, strict=True) if kind == "dropped"]
    buckets = {"within_5s": 0, "within_30s": 0, "over_30s": 0}
    for call in dropped:
        buckets[drop_bucket(call.duration_s)] += 1
    return {
        "finished": len(calls),
        "completed": {
            "total": done,
            "by_outcome": [
                {"key": key, "label": label, "count": completed[key]}
                for key, label in COMPLETED.items()
            ],
        },
        "dropped": {"total": len(dropped), **buckets},
    }


def load_pricing(path: Path | None = None) -> dict[str, Any]:
    target = path or repo_root() / "data" / "catalog" / "pricing.yaml"
    raw = yaml.safe_load(target.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("pricing file is not a mapping")
    return raw


def call_cost(call: CallFacts, pricing: dict[str, Any]) -> dict[str, float]:
    """Rupees spent on this call, per model."""
    tokens_in = sum(_number(t.get("llm_input_tokens")) or 0 for t in call.turns)
    tokens_out = sum(_number(t.get("llm_output_tokens")) or 0 for t in call.turns)
    chars = sum(_number(t.get("tts_chars")) or 0 for t in call.turns)
    stt, llm, tts = pricing["stt"], pricing["llm"], pricing["tts"]
    return {
        "stt": call.duration_s / 60 * float(stt["per_minute"]),
        "llm": tokens_in / 1e6 * float(llm["input_per_million_tokens"])
        + tokens_out / 1e6 * float(llm["output_per_million_tokens"]),
        "tts": chars / 1e4 * float(tts["per_10k_characters"]),
    }


def cost_summary(calls: list[CallFacts], pricing: dict[str, Any]) -> dict[str, Any]:
    totals = {"stt": 0.0, "llm": 0.0, "tts": 0.0}
    for call in calls:
        for key, value in call_cost(call, pricing).items():
            totals[key] += value
    count = len(calls)
    grand = sum(totals.values())
    names = {key: str(pricing[key]["model"]) for key in totals}
    kinds = {"stt": "Speech to text", "llm": "Language model", "tts": "Text to speech"}
    return {
        "currency": str(pricing.get("currency", "INR")),
        "calls": count,
        "per_call": grand / count if count else None,
        "models": [
            {
                "key": key,
                "kind": kinds[key],
                "model": names[key],
                "per_call": totals[key] / count if count else None,
                "total": totals[key],
            }
            for key in ("stt", "llm", "tts")
        ],
    }


def build_summary(calls: list[CallFacts], pricing: dict[str, Any]) -> dict[str, Any]:
    return {
        "latency": latency_summary(calls),
        "outcomes": outcome_summary(calls),
        "cost": cost_summary(calls, pricing),
    }
