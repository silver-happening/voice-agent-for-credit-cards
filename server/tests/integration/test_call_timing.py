"""A finished reply is stored on the call when Postgres is up."""

from __future__ import annotations

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    BotStoppedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from sqlalchemy import select

from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.models import CallEventRow, TurnRow
from cardagent.pipeline.live import LiveCall
from cardagent.telemetry.timing import TimingTelemetry
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import CallStartParams
from tests.integration.conftest import MemoryDatabase

CATALOG = load_catalog()
_MS = 1_000_000


def _params() -> CallStartParams:
    return CallStartParams(
        call_id=uuid7(),
        visitor_id=uuid7(),
        phone_e164="+919876543210",
        persona_id=None,
        client_tz="Asia/Kolkata",
        remote_ip_hash="hash",
    )


async def test_a_timed_reply_is_stored_on_the_call(db: MemoryDatabase) -> None:
    call = LiveCall(CATALOG, factory=db.factory)
    params = _params()
    await call.open(params)
    timing = TimingTelemetry()
    timing.bind(params.call_id, db.factory)
    await timing.observer.note(UserStoppedSpeakingFrame(), 0)
    await timing.observer.note(BotStartedSpeakingFrame(), 700 * _MS)
    await timing.observer.note(BotStoppedSpeakingFrame(), 900 * _MS)
    await timing.stop()

    async with db.session() as session:
        turn = await session.scalar(select(TurnRow).where(TurnRow.call_id == params.call_id))
        event = await session.scalar(
            select(CallEventRow).where(
                CallEventRow.call_id == params.call_id,
                CallEventRow.event_type == "turn.metrics",
            )
        )
    assert turn is not None
    assert turn.metrics is not None
    assert turn.metrics["voice_to_voice_ms"] == 700
    assert turn.metrics["guard_ms"] is None
    assert event is not None
    assert event.event_type == "turn.metrics"
    assert event.payload["voice_to_voice_ms"] == 700
