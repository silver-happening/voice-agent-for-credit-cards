"""A queue for timing events. A full queue drops notices and keeps the timings."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

Writer = Callable[[list[dict[str, Any]]], Awaitable[None]]

# Notices can go. A finished turn and an error stay.
_DROPPABLE = frozenset({"turn.assistant_started", "call.finalised"})


class EventSink:
    """Hold events until ``flush_size`` or an explicit flush.

    ``capacity`` is the most events kept. A new notice is dropped when the
    queue is full. A new timing pushes out an older notice when one is there.
    """

    def __init__(
        self,
        writer: Writer | None = None,
        *,
        capacity: int = 200,
        flush_size: int = 50,
    ) -> None:
        self._writer = writer
        self._capacity = capacity
        self._flush_size = flush_size
        self._items: list[dict[str, Any]] = []
        self.dropped = 0

    def __len__(self) -> int:
        return len(self._items)

    def put(self, item: dict[str, Any]) -> None:
        """Queue an item from synchronous code. The timer flushes it."""
        self._put(item)

    async def offer(self, item: dict[str, Any]) -> None:
        self._put(item)
        if len(self._items) >= self._flush_size:
            await self.flush()

    async def flush(self) -> None:
        if not self._items:
            return
        batch = self._items
        self._items = []
        if self._writer is None:
            return
        await self._writer(batch)

    def _put(self, item: dict[str, Any]) -> None:
        if len(self._items) < self._capacity:
            self._items.append(item)
            return
        kind = str(item.get("type", ""))
        if kind in _DROPPABLE:
            self.dropped += 1
            return
        for index, old in enumerate(self._items):
            if str(old.get("type", "")) in _DROPPABLE:
                del self._items[index]
                self.dropped += 1
                self._items.append(item)
                return
        self.dropped += 1
