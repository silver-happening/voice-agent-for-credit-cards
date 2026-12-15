"""A finished call stores its score when Postgres is up."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from cardagent.contracts.turn_schema import Role, Turn
from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.models import CallEvalRow, CallRow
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


async def test_finishing_a_call_stores_the_score(
    db: MemoryDatabase, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("JUDGE_ENABLED", "0")
    call = LiveCall(CATALOG, factory=db.factory)
    params = _params()
    await call.open(params)
    # move_stage refuses a card nothing on the call points to: here the caller named it.
    call.named.add("hdfc-millennia")
    moved = await call.dispatch(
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
                    "metrics": {
                        "voice_to_voice_ms": 700,
                        "llm_ttft_ms": 180,
                        "stt_final_ms": 250,
                        "tts_ttfb_ms": 90,
                    },
                    "guardrail_flags": [],
                }
            )
        )
        await session.commit()
    await call.finish("user_hangup")

    async with db.session() as session:
        score = await session.get(CallEvalRow, params.call_id)
        stored = await session.get(CallRow, params.call_id)
    assert score is not None
    assert score.v2v_p50 == 700
    assert score.fact_accuracy == 0
    assert score.compliance_passed is False
    assert score.recommendation_fit is None
    assert stored is not None
    assert stored.eval_status == "done"
