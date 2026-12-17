"""Grade stored calls that were finished before the judge existed.

``python -m cardagent.evals.backfill`` lists the calls it would grade and changes
nothing. Add ``--apply`` to score them. Each graded call has its stored score
replaced by the same score a live call gets: figures, rules, reply time, then the
judge grades. A call needs both a caller line and an agent line to be graded, so
calls that were dropped before anyone spoke are skipped.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from cardagent.evals.judge import JUDGE_SUFFIX
from cardagent.evals.store import _has_dialogue, _load_dialogue, judge_config, store_score
from cardagent.memory.db import database_url
from cardagent.memory.models import CallEvalRow, CallEventRow, CallRow


def card_from(stage_cards: list[Any], recommended: Any) -> str | None:
    """The card the call ended on: the last one a stage change named, else the last recommended."""
    for card in reversed(stage_cards):
        if isinstance(card, str) and card:
            return card
    if isinstance(recommended, list):
        for card in reversed(recommended):
            if isinstance(card, str) and card:
                return card
    return None


async def _card_id(session: AsyncSession, call: CallRow) -> str | None:
    payloads = (
        await session.execute(
            select(CallEventRow.payload)
            .where(CallEventRow.call_id == call.call_id, CallEventRow.event_type == "stage.changed")
            .order_by(CallEventRow.ts)
        )
    ).scalars()
    cards = [p.get("card_id") for p in payloads if isinstance(p, dict)]
    return card_from(cards, call.recommended_card_ids)


async def find_calls(
    factory: async_sessionmaker[AsyncSession], *, force: bool, limit: int
) -> list[tuple[str, str | None, str | None]]:
    """(call_id, card_id, outcome) for each finished call the judge can grade."""
    found: list[tuple[str, str | None, str | None]] = []
    async with factory() as session:
        calls = (
            await session.scalars(
                select(CallRow)
                .where(CallRow.ended_at.is_not(None))
                .order_by(CallRow.started_at.desc())
            )
        ).all()
        for call in calls:
            if limit and len(found) >= limit:
                break
            if not _has_dialogue(await _load_dialogue(session, call.call_id)):
                continue
            stored = await session.get(CallEvalRow, call.call_id)
            version = stored.document.get("evaluator_version") if stored else None
            if not force and isinstance(version, str) and version.endswith(JUDGE_SUFFIX):
                continue
            found.append((call.call_id, await _card_id(session, call), call.outcome))
    return found


async def _run(args: argparse.Namespace) -> int:
    engine = create_async_engine(database_url())
    factory = async_sessionmaker(engine, expire_on_commit=False)
    try:
        calls = await find_calls(factory, force=args.force, limit=args.limit)
        if not calls:
            print("nothing to grade: every call with a conversation is already judged")
            return 0
        print(f"{len(calls)} call(s) can be graded")
        if not args.apply:
            for call_id, card_id, outcome in calls:
                print(f"  {call_id} card={card_id or '-'} outcome={outcome or '-'}")
            print("dry run: nothing changed. Add --apply to grade them.")
            return 0
        if judge_config() is None:
            print(
                "set SARVAM_API_KEY (or JUDGE_API_KEY) and leave JUDGE_ENABLED on", file=sys.stderr
            )
            return 1
        gate = asyncio.Semaphore(args.concurrency)
        failed = 0

        async def one(call_id: str, card_id: str | None, outcome: str | None) -> None:
            nonlocal failed
            async with gate:
                await store_score(factory, call_id=call_id, card_id=card_id, outcome=outcome)
            async with factory() as session:
                stored = await session.get(CallEvalRow, call_id)
            version = stored.document.get("evaluator_version", "") if stored else ""
            ok = isinstance(version, str) and version.endswith(JUDGE_SUFFIX)
            failed += 0 if ok else 1
            print(f"  {call_id} {'judged' if ok else 'NOT judged (see server log reason)'}")

        await asyncio.gather(*(one(*call) for call in calls))
        print(f"done: {len(calls) - failed} judged, {failed} not judged")
        return 1 if failed else 0
    finally:
        await engine.dispose()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m cardagent.evals.backfill")
    parser.add_argument("--apply", action="store_true", help="grade the calls (default: list only)")
    parser.add_argument("--force", action="store_true", help="also re-grade calls already judged")
    parser.add_argument("--limit", type=int, default=0, help="grade at most this many calls")
    parser.add_argument("--concurrency", type=int, default=2)
    return asyncio.run(_run(parser.parse_args(argv)))


if __name__ == "__main__":
    raise SystemExit(main())
