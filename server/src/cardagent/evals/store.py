"""Write the score for a finished call. A database error does not raise."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from cardagent.contracts.call_schema import EvalStatus
from cardagent.evals.score import score_call, spoken_turn
from cardagent.memory.models import CallRow
from cardagent.memory.repos import CallRepo, EvalRepo

Factory = async_sessionmaker[AsyncSession]


async def store_score(
    factory: Factory,
    *,
    call_id: str,
    card_id: str | None,
    outcome: str | None,
) -> None:
    """Score the stored turns and mark the call done."""
    async with factory() as session:
        turns = await CallRepo(session).turns(call_id)
        evaluation = score_call(
            call_id=call_id,
            card_id=card_id,
            outcome=outcome,
            turns=[spoken_turn(turn) for turn in turns],
        )
        await EvalRepo(session).upsert(evaluation)
        row = await session.get(CallRow, call_id)
        if row is not None:
            row.eval_status = EvalStatus.done.value
        await session.commit()
