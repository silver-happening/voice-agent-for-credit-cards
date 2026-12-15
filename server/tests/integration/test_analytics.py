"""A finished call shows up on the analytics read when Postgres is up."""

from __future__ import annotations

from datetime import UTC, datetime

from cardagent.api.analytics import read_call, read_finished_calls
from cardagent.contracts.turn_schema import Role, Turn
from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.repos import CallRepo
from cardagent.pipeline.live import LiveCall
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import CallStartParams
from tests.integration.conftest import MemoryDatabase

CATALOG = load_catalog()


def _params() -> CallStartParams:
    return CallStartParams(
        call_id=uuid7(),
        visitor_id=uuid7(),
        phone_e164="+919876543210",
        persona_id=None,
        client_tz="Asia/Kolkata",
        remote_ip_hash="hash",
    )


async def test_a_finished_call_is_listed_with_its_score(db: MemoryDatabase) -> None:
    live = LiveCall(CATALOG, factory=db.factory)
    params = _params()
    await live.open(params)
    async with db.session() as session:
        before = await read_finished_calls(session)
    assert before == []

    live.note_caller_line("Tell me about the Millennia card")  # a card must be ranked or named
    moved = await live.dispatch(
        "move_stage",
        {"stage": "explain", "card_id": "hdfc-millennia"},
    )
    assert moved["ok"] is True
    now = datetime.now(UTC)
    async with db.session() as session:
        await CallRepo(session).add_turn(
            Turn.model_validate(
                {
                    "turn_id": uuid7(),
                    "call_id": params.call_id,
                    "index": 0,
                    "role": Role.assistant.value,
                    "text": "The Millennia annual fee is ₹99999.",
                    "interrupted": False,
                    "started_at": now,
                    "ended_at": now,
                    "metrics": {"voice_to_voice_ms": 700},
                    "guardrail_flags": [],
                }
            )
        )
        await session.commit()
    await live.finish("user_hangup")

    async with db.session() as session:
        listed = await read_finished_calls(session)
        detail = await read_call(session, params.call_id)
    assert len(listed) == 1
    row = listed[0]
    assert row["call_id"] == params.call_id
    assert row["phone_e164"] == "+919876543210"
    assert row["reply"]["recorded"] is True
    assert row["reply"]["p50_ms"] == 700
    assert row["figures"]["checked"] is True
    assert row["figures"]["correct"] == 0
    assert row["figures"]["total"] == 1
    assert row["rules_held"] is False
    assert detail is not None
    assert detail["score"]["quality"]["tone_empathy"] is None
    assert detail["turns"][0]["text"].startswith("The Millennia")
