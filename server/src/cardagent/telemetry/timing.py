"""Timing for a live call. Writing the numbers never blocks the audio path."""

from __future__ import annotations

import asyncio
import contextlib
from datetime import UTC, datetime
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from cardagent.contracts.turn_schema import Role, Turn
from cardagent.memory.repos import CallRepo, StoredEvent
from cardagent.telemetry.observer import TimingObserver
from cardagent.telemetry.sink import EventSink
from cardagent.transport.ids import uuid7

logger = structlog.get_logger("cardagent.telemetry")

# Events kept as the call journey, in the order they happened.
JOURNAL_EVENTS = frozenset(
    {
        "stage.changed",
        "tool.called",
        "tool.result",
        "retrieval.done",
        "turn.interrupted",
        "handoff.created",
        "greeting.queued",
        "utterance",
    }
)

Factory = async_sessionmaker[AsyncSession]


class TimingTelemetry:
    """Observer plus a queue. Postgres is used when a call row exists."""

    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []
        self.turns: list[dict[str, Any]] = []
        self._factory: Factory | None = None
        self._call_id = ""
        self._warned = False
        self.sink = EventSink(self._write)
        self.observer = TimingObserver(self.sink)
        self.observer.on_notice = self._journal
        self._task: asyncio.Task[None] | None = None

    def bind(self, call_id: str, factory: Factory | None = None) -> None:
        self._call_id = call_id
        self.observer.call_id = call_id
        self._factory = factory

    def emit(self, name: str, /, **payload: Any) -> None:
        if name == "retrieval.done":
            latency = payload.get("latency_ms")
            if isinstance(latency, int | float) and not isinstance(latency, bool):
                self.observer.note_retrieval(float(latency))
        elif name == "guard.checked":
            latency = payload.get("latency_ms")
            if isinstance(latency, int | float) and not isinstance(latency, bool):
                self.observer.note_guard(float(latency))
        self.events.append({"name": name, **payload})
        if name in JOURNAL_EVENTS:
            self._journal(name, payload)
        elif name == "guard.checked":
            for flag in payload.get("flags") or []:
                if isinstance(flag, dict):
                    self._journal("guardrail.triggered", flag)

    def _journal(self, name: str, payload: dict[str, Any]) -> None:
        self.sink.put(
            {
                "kind": "journal",
                "type": name,
                "ts": datetime.now(UTC),
                "payload": dict(payload),
            }
        )

    async def start(self) -> None:
        if self._task is not None:
            return
        self._task = asyncio.create_task(self._flush_loop())

    async def stop(self) -> None:
        task = self._task
        self._task = None
        if task is not None:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        await self.observer.close()
        await self.sink.flush()

    async def _flush_loop(self) -> None:
        while True:
            await asyncio.sleep(1)
            await self.sink.flush()

    async def _write(self, batch: list[dict[str, Any]]) -> None:
        turns = [item for item in batch if item.get("kind") == "turn"]
        journal = [item for item in batch if item.get("kind") == "journal"]
        self.turns.extend(turns)
        if self._factory is None or not self._call_id:
            return
        try:
            async with self._factory() as session:
                repo = CallRepo(session)
                now = datetime.now(UTC)
                for item in turns:
                    await repo.add_turn(_turn(self._call_id, item, now))
                    await repo.add_events([_stored(self._call_id, item, now)])
                if journal:
                    await repo.add_events(
                        [
                            StoredEvent(
                                id=uuid7(),
                                call_id=self._call_id,
                                ts=item["ts"],
                                type=str(item["type"]),
                                payload=item["payload"],
                            )
                            for item in journal
                        ]
                    )
                await session.commit()
        except Exception:
            if not self._warned:
                logger.warning("call timing was not stored")
                self._warned = True


def _turn(call_id: str, item: dict[str, Any], now: datetime) -> Turn:
    metrics = item.get("metrics")
    return Turn.model_validate(
        {
            "turn_id": uuid7(),
            "call_id": call_id,
            "index": item.get("index", 0),
            "role": Role.assistant.value,
            "text": item.get("text") or "(turn)",
            "interrupted": False,
            "started_at": now,
            "ended_at": now,
            "metrics": metrics,
            "guardrail_flags": [],
        }
    )


def _stored(call_id: str, item: dict[str, Any], now: datetime) -> StoredEvent:
    metrics = item.get("metrics")
    payload = metrics if isinstance(metrics, dict) else {}
    return StoredEvent(
        id=uuid7(),
        call_id=call_id,
        ts=now,
        type="turn.metrics",
        payload={"index": item.get("index", 0), **payload},
    )
