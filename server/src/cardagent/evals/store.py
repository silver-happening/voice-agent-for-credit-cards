"""Write the score for a finished call. A database error does not raise.

The figure, rule, and reply-time score is stored first and the call is marked done.
Then the judge grades the call and the stored score is replaced with the graded one.
A missing key, a slow judge, or a bad reply leaves the first score in place.
"""

from __future__ import annotations

import asyncio
import logging
import os
from typing import Literal

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from cardagent.contracts.call_schema import EvalStatus
from cardagent.evals.judge import (
    JudgeConfig,
    JudgeError,
    Verdict,
    apply_verdict,
    assess_acceptable,
    config_from_env,
    judge_turns,
)
from cardagent.evals.score import SpokenTurn, score_call, spoken_turn
from cardagent.memory.models import CallEventRow, CallRow
from cardagent.memory.repos import CallRepo, EvalRepo

logger = logging.getLogger("cardagent.evals")

Factory = async_sessionmaker[AsyncSession]

JUDGE_TIMEOUT_S = 45.0
_OFF = frozenset({"0", "false", "off", "no"})


def judge_config() -> JudgeConfig | None:
    """The judge settings from the environment, or None when it is off or has no key."""
    if os.environ.get("JUDGE_ENABLED", "").strip().lower() in _OFF:
        return None
    try:
        return config_from_env()
    except JudgeError:
        return None


async def store_score(
    factory: Factory,
    *,
    call_id: str,
    card_id: str | None,
    outcome: str | None,
    judge: JudgeConfig | Literal["env"] | None = "env",
    client: httpx.AsyncClient | None = None,
) -> None:
    """Score the stored turns, mark the call done, then add the judge grades."""
    async with factory() as session:
        turns = await CallRepo(session).turns(call_id)
        dialogue = await _load_dialogue(session, call_id)
        spoken = _scoring_turns(dialogue, [spoken_turn(turn) for turn in turns])
        evaluation = score_call(call_id=call_id, card_id=card_id, outcome=outcome, turns=spoken)
        await EvalRepo(session).upsert(evaluation)
        row = await session.get(CallRow, call_id)
        if row is not None:
            row.eval_status = EvalStatus.done.value
        await session.commit()

    config = judge_config() if judge == "env" else judge
    if config is None or not _has_dialogue(dialogue):
        return
    try:
        verdict = await asyncio.wait_for(
            _ask(config, dialogue, card_id=card_id, outcome=outcome, client=client),
            JUDGE_TIMEOUT_S,
        )
        judged = apply_verdict(evaluation, verdict)
        async with factory() as session:
            await EvalRepo(session).upsert(judged)
            await session.commit()
    except Exception as exc:
        logger.warning(
            "judge skipped call_id=%s reason=%s", call_id, str(exc) or type(exc).__name__
        )
        return
    acceptable, reasons = assess_acceptable(judged.scores.model_dump(), spoken)
    logger.info(
        "judged call_id=%s acceptable=%s reasons=%s",
        call_id,
        "y" if acceptable else "n",
        "; ".join(reasons),
    )


async def _load_dialogue(session: AsyncSession, call_id: str) -> list[SpokenTurn]:
    """Both sides of the call, from the ``utterance`` events the bot journals.

    The ``turns`` table holds timing rows only, so it cannot show what the caller said.
    """
    rows = (
        await session.execute(
            select(CallEventRow.payload)
            .where(CallEventRow.call_id == call_id, CallEventRow.event_type == "utterance")
            .order_by(CallEventRow.ts)
        )
    ).scalars()
    lines: list[SpokenTurn] = []
    for payload in rows:
        if not isinstance(payload, dict):
            continue
        role, text = payload.get("role"), str(payload.get("text") or "").strip()
        if role not in ("user", "assistant") or not text:
            continue
        lines.append(
            SpokenTurn(
                index=len(lines),
                role=role,
                text=text,
                interrupted=bool(payload.get("interrupted")),
            )
        )
    return lines


def _scoring_turns(dialogue: list[SpokenTurn], timing: list[SpokenTurn]) -> list[SpokenTurn]:
    """What ``score_call`` reads: the real lines, plus the timing of each reply.

    The ``turns`` rows are written with the caller's words under ``role=assistant``, so
    their text must not be checked as the agent's. Only their timings are kept. A call
    with no stored lines falls back to the rows as they are.
    """
    if not dialogue:
        return timing
    kept = list(dialogue)
    for row in timing:
        if any(
            value is not None
            for value in (row.voice_to_voice_ms, row.llm_ttft_ms, row.stt_final_ms, row.tts_ttfb_ms)
        ):
            kept.append(
                SpokenTurn(
                    index=len(kept),
                    role="timing",
                    text="",
                    voice_to_voice_ms=row.voice_to_voice_ms,
                    llm_ttft_ms=row.llm_ttft_ms,
                    stt_final_ms=row.stt_final_ms,
                    tts_ttfb_ms=row.tts_ttfb_ms,
                )
            )
    return kept


def _has_dialogue(turns: list[SpokenTurn]) -> bool:
    roles = {turn.role for turn in turns if turn.text.strip()}
    return {"user", "assistant"} <= roles


async def _ask(
    config: JudgeConfig,
    turns: list[SpokenTurn],
    *,
    card_id: str | None,
    outcome: str | None,
    client: httpx.AsyncClient | None,
) -> Verdict:
    if client is not None:
        return await judge_turns(client, config, turns, card_id=card_id, outcome=outcome)
    async with httpx.AsyncClient(timeout=httpx.Timeout(40.0, connect=10.0)) as owned:
        return await judge_turns(owned, config, turns, card_id=card_id, outcome=outcome)
