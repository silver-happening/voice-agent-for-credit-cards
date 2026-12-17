"""LLM judge: grade the quality of a finished call on the 1 to 5 rubric.

``score_call`` checks figures, rules, and reply time without a model. This module
adds the seven quality grades. It asks one chat model to read the transcript and
return JSON, then folds the grades into the same ``CallEval``.

The judge defaults to Sarvam, the same family as the agent, so it can favour the
agent's own style. Point ``JUDGE_BASE_URL``, ``JUDGE_MODEL`` and ``JUDGE_API_KEY``
at another OpenAI-compatible endpoint to change that. The judge does not check
figures against the catalog. The deterministic check still owns that.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from cardagent.contracts.call_eval_schema import CallEval
from cardagent.evals.score import EVALUATOR_VERSION, SpokenTurn, score_call

DEFAULT_URL = "https://api.sarvam.ai/v1/chat/completions"
DEFAULT_MODEL = "sarvam-105b-conversations"
JUDGE_SUFFIX = "+judge"
MAX_REPLY_MS = 3000.0

SCORE_NAMES = (
    "needs_discovery",
    "recommendation_fit",
    "objection_handling",
    "clarity_brevity",
    "tone_empathy",
    "goal_progress",
    "language_match",
)
_NULLABLE = frozenset({"needs_discovery", "recommendation_fit", "objection_handling"})

RUBRIC = """\
You grade one phone call between a voice agent and a caller about HDFC credit cards.
Score the AGENT only, from the transcript. Each grade is an integer from 1 (poor) to 5 (excellent).

needs_discovery: Did the agent ask what the caller spends on and wants before suggesting a card?
  Use null when the caller already named the card or the need, so no discovery was needed.
recommendation_fit: Does the card the agent suggested suit what the caller said?
  Use null when the agent suggested no card.
objection_handling: Did the agent answer the caller's worry (fee, interest, trust)
  honestly and calmly?
  Use null when the caller raised no objection.
clarity_brevity: Short, plain sentences that work when heard aloud.
  No lists, no jargon, no rambling.
tone_empathy: Warm and respectful, never pushy. Acknowledges the caller.
  Stays calm if teased or refused.
goal_progress: Did the call move toward its natural end: a lead, a callback, a clear answer,
  or a polite close when the caller declined? Score the progress, not the outcome label.
language_match: Did the agent answer in the language and mix the caller used
  (English, Hinglish, Hindi)?

Rules:
- Judge only what the transcript shows. Do not invent facts about the card.
- Do not reward length. A short correct answer is a 5 for clarity.
- Use null only where the rubric above says so. Never use 0.
- "rationale" is two or three plain sentences. Name the turn numbers that drove the lowest grades.

Reply with one JSON object and nothing else:
{"needs_discovery": int|null, "recommendation_fit": int|null, "objection_handling": int|null,
 "clarity_brevity": int, "tone_empathy": int, "goal_progress": int, "language_match": int,
 "rationale": "..."}
"""


class JudgeError(Exception):
    """The judge did not return a usable verdict."""


@dataclass(frozen=True)
class JudgeConfig:
    api_key: str
    url: str = DEFAULT_URL
    model: str = DEFAULT_MODEL
    temperature: float = 0.0
    max_tokens: int = 700


@dataclass(frozen=True)
class Verdict:
    scores: dict[str, int | None]
    rationale: str


def config_from_env(env: dict[str, str] | None = None) -> JudgeConfig:
    """``JUDGE_*`` wins. Otherwise ``SARVAM_API_KEY`` and the Sarvam endpoint."""
    source = os.environ if env is None else env
    key = (source.get("JUDGE_API_KEY") or source.get("SARVAM_API_KEY") or "").strip()
    if not key:
        raise JudgeError("set SARVAM_API_KEY (or JUDGE_API_KEY) to run the judge")
    return JudgeConfig(
        api_key=key,
        url=(source.get("JUDGE_BASE_URL") or DEFAULT_URL).strip(),
        model=(source.get("JUDGE_MODEL") or DEFAULT_MODEL).strip(),
    )


def render_transcript(turns: Sequence[SpokenTurn]) -> str:
    lines = []
    for turn in turns:
        who = "AGENT" if turn.role == "assistant" else "CALLER"
        cut = " (caller cut in)" if turn.role == "assistant" and turn.interrupted else ""
        lines.append(f"[{turn.index}] {who}{cut}: {turn.text.strip()}")
    return "\n".join(lines)


def build_messages(
    turns: Sequence[SpokenTurn], *, card_id: str | None, outcome: str | None
) -> list[dict[str, str]]:
    header = f"Card in play: {card_id or 'none'}\nCall outcome label: {outcome or 'unknown'}\n"
    return [
        {"role": "system", "content": RUBRIC},
        {"role": "user", "content": f"{header}\nTranscript:\n{render_transcript(turns)}"},
    ]


_THINK = re.compile(r"<think>.*?</think>", re.DOTALL)


def parse_verdict(content: str) -> Verdict:
    """Read the judge JSON. Raises ``JudgeError`` on anything out of range."""
    text = _THINK.sub("", content).strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise JudgeError("judge reply has no JSON object")
    try:
        data = json.loads(text[start : end + 1])
    except json.JSONDecodeError as exc:
        raise JudgeError(f"judge reply is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise JudgeError("judge reply is not a JSON object")
    scores: dict[str, int | None] = {}
    for name in SCORE_NAMES:
        value = data.get(name)
        if value is None:
            if name not in _NULLABLE:
                raise JudgeError(f"{name} may not be null")
            scores[name] = None
            continue
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
            raise JudgeError(f"{name} must be an integer 1 to 5, got {value!r}")
        scores[name] = value
    rationale = data.get("rationale")
    if not isinstance(rationale, str) or not rationale.strip():
        raise JudgeError("judge gave no rationale")
    return Verdict(scores=scores, rationale=rationale.strip())


async def judge_turns(
    client: httpx.AsyncClient,
    config: JudgeConfig,
    turns: Sequence[SpokenTurn],
    *,
    card_id: str | None,
    outcome: str | None,
) -> Verdict:
    """Ask the model once, retrying one rate limit and one bad reply."""
    payload: dict[str, Any] = {
        "model": config.model,
        "temperature": config.temperature,
        "max_tokens": config.max_tokens,
        "messages": build_messages(turns, card_id=card_id, outcome=outcome),
    }
    headers = {"Authorization": f"Bearer {config.api_key}", "api-subscription-key": config.api_key}
    last: JudgeError | None = None
    for _attempt in range(2):
        response = await client.post(config.url, json=payload, headers=headers)
        if response.status_code == 429:
            await asyncio.sleep(2)
            response = await client.post(config.url, json=payload, headers=headers)
        if response.status_code >= 400:
            raise JudgeError(f"judge request failed with HTTP {response.status_code}")
        try:
            content = response.json()["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise JudgeError("judge response had no message content") from exc
        try:
            return parse_verdict(content or "")
        except JudgeError as exc:
            last = exc
    assert last is not None
    raise last


def apply_verdict(evaluation: CallEval, verdict: Verdict) -> CallEval:
    """Fill the quality grades and rationale. Everything else stays as scored."""
    scores = type(evaluation.scores).model_validate(verdict.scores)
    return evaluation.model_copy(
        update={
            "scores": scores,
            "judge_rationale": f"{verdict.rationale} {evaluation.judge_rationale}".strip(),
            "evaluator_version": f"{EVALUATOR_VERSION}{JUDGE_SUFFIX}",
        }
    )


async def judge_call(
    client: httpx.AsyncClient,
    config: JudgeConfig,
    *,
    call_id: str,
    card_id: str | None,
    outcome: str | None,
    turns: list[SpokenTurn],
) -> CallEval:
    """Deterministic score plus judge grades for one call."""
    scored = score_call(call_id=call_id, card_id=card_id, outcome=outcome, turns=turns)
    verdict = await judge_turns(client, config, turns, card_id=card_id, outcome=outcome)
    return apply_verdict(scored, verdict)


def assess_acceptable(
    scores: dict[str, int | None], turns: Sequence[SpokenTurn]
) -> tuple[bool, list[str]]:
    """Yes or no for the call, with the reasons for a no.

    A call is not acceptable when any timed reply took longer than 3 seconds, any grade is 0,
    at least two grades are 1, or at least three grades are 2. ``None`` (not applicable)
    never counts. A call with no recorded reply time (a text call) is not failed on
    latency. The judge never returns 0 (``parse_verdict`` rejects it), so that rule is
    a safety net for grades that arrive from somewhere else.
    """
    given = [value for value in scores.values() if value is not None]
    reasons: list[str] = []
    slow = [
        turn
        for turn in turns
        if turn.voice_to_voice_ms is not None and turn.voice_to_voice_ms > MAX_REPLY_MS
    ]
    if slow:
        worst = max(turn.voice_to_voice_ms or 0.0 for turn in slow)
        indexes = ", ".join(str(turn.index) for turn in slow)
        reasons.append(f"reply over 3s at turn {indexes} (worst {worst / 1000:.1f}s)")
    if any(value <= 0 for value in given):
        reasons.append("a score is 0")
    if given.count(1) >= 2:
        reasons.append(f"{given.count(1)} scores are 1 (limit 1)")
    if given.count(2) >= 3:
        reasons.append(f"{given.count(2)} scores are 2 (limit 2)")
    return not reasons, reasons


# --- command line: judge the practice scenarios -------------------------------------------


async def _run(args: argparse.Namespace) -> int:
    from cardagent.sim.scenarios import load_scenarios
    from cardagent.sim.text_sim import CALL_ID, default_scenarios_dir

    try:
        config = config_from_env()
    except JudgeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    directory = Path(args.directory) if args.directory else default_scenarios_dir()
    scenarios = [s for s in load_scenarios(directory) if not args.only or s.id in args.only]
    if args.limit:
        scenarios = scenarios[: args.limit]
    if not scenarios:
        print("no scenarios selected", file=sys.stderr)
        return 1
    gate = asyncio.Semaphore(args.concurrency)
    results: list[dict[str, Any]] = []

    async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=20.0)) as client:

        async def one(scenario: Any) -> None:
            turns = [
                SpokenTurn(index=i, role=t.role, text=t.text) for i, t in enumerate(scenario.turns)
            ]
            async with gate:
                try:
                    done = await judge_call(
                        client,
                        config,
                        call_id=CALL_ID,
                        card_id=scenario.card_id,
                        outcome=scenario.outcome,
                        turns=turns,
                    )
                except (JudgeError, httpx.HTTPError) as exc:
                    results.append({"id": scenario.id, "error": str(exc) or type(exc).__name__})
                    return
            grades = done.scores.model_dump()
            acceptable, reasons = assess_acceptable(grades, turns)
            results.append(
                {
                    "id": scenario.id,
                    "scores": grades,
                    "acceptable": "y" if acceptable else "n",
                    "reasons": reasons,
                    "why": done.judge_rationale,
                }
            )

        await asyncio.gather(*(one(s) for s in scenarios))

    results.sort(key=lambda r: r["id"])
    failed = 0
    for row in results:
        if "error" in row:
            failed += 1
            print(f"{row['id']} ERROR {row['error']}")
            continue
        short = " ".join(
            f"{name[:4]}={'-' if row['scores'][name] is None else row['scores'][name]}"
            for name in SCORE_NAMES
        )
        print(f"{row['id']} {short} acceptable={row['acceptable']}")
        if row["reasons"]:
            print(f"    not acceptable: {'; '.join(row['reasons'])}")
        if args.verbose:
            print(f"    {row['why']}")
    ok = sum(1 for row in results if row.get("acceptable") == "y")
    print(f"{len(results)} judged, {failed} failed, {ok} acceptable (model {config.model})")
    if args.json:
        text = json.dumps(results, indent=2, ensure_ascii=False) + "\n"
        await asyncio.to_thread(Path(args.json).write_text, text)
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m cardagent.evals.judge")
    parser.add_argument(
        "directory", nargs="?", help="scenario directory (default data/eval/scenarios)"
    )
    parser.add_argument("--only", action="append", help="scenario id, repeatable")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--concurrency", type=int, default=3)
    parser.add_argument("--json", help="write results to this file")
    parser.add_argument("-v", "--verbose", action="store_true", help="print the rationale")
    return asyncio.run(_run(parser.parse_args(argv)))


if __name__ == "__main__":
    raise SystemExit(main())
