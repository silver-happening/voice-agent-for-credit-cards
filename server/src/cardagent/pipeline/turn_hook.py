"""Runs a callback each time a caller's turn is about to go to the model.

It sits just in front of the model, after the search note is added. The callback
may change the context (the stage task, the tool list) before the model reads it,
so a stage change the server can decide itself costs no extra model call.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from pipecat.frames.frames import Frame, LLMContextFrame
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor


class TurnHook(FrameProcessor):
    def __init__(self, before_reply: Callable[[Any], Awaitable[None]], **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._before_reply = before_reply

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if (
            isinstance(frame, LLMContextFrame)
            and direction == FrameDirection.DOWNSTREAM
            and not frame.speculation
        ):
            await self._before_reply(frame.context)
        await self.push_frame(frame, direction)
