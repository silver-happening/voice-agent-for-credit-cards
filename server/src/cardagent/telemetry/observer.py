"""Watch the pipeline clock and time each reply."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    BotStoppedSpeakingFrame,
    ErrorFrame,
    Frame,
    LLMContextUserTurnFrame,
    MetricsFrame,
    TranscriptionFrame,
    TTSStartedFrame,
    UserStoppedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.metrics.metrics import (
    LLMUsageMetricsData,
    TTFAMetricsData,
    TTFATMetricsData,
    TTFBMetricsData,
    TTSUsageMetricsData,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed

from cardagent.contracts.turn_metrics_schema import TurnMetrics
from cardagent.telemetry.metrics import TurnSpan, to_metrics
from cardagent.telemetry.sink import EventSink


class TimingObserver(BaseObserver):
    """Record hearing, lookup, first words, voice, and the gap between them."""

    def __init__(self, sink: EventSink, *, call_id: str = "") -> None:
        super().__init__(observe_every_push=False)
        self.sink = sink
        self.call_id = call_id
        self.completed: list[TurnMetrics] = []
        self._span: TurnSpan | None = None
        self._index = -1
        self._pending_retrieval: float | None = None
        self._pending_guard: float | None = None
        self._speech_end_ns: int | None = None
        self._early_transcript_ns: int | None = None
        # Set by the telemetry that owns this observer: records a notice on the call journey.
        self.on_notice: Callable[[str, dict[str, Any]], None] | None = None
        self._seen_notices: set[str] = set()

    async def on_push_frame(self, data: FramePushed) -> None:
        if not data.first_push:
            return
        await self.note(data.frame, data.timestamp)

    async def note(self, frame: Frame, timestamp_ns: int) -> None:
        """Apply one frame. ``timestamp_ns`` is the pipeline clock."""
        self._notice_for(frame)
        if isinstance(frame, VADUserStoppedSpeakingFrame):
            self._speech_end_ns = timestamp_ns - int(frame.stop_secs * 1_000_000_000)
            self._early_transcript_ns = None
            return
        if isinstance(frame, TranscriptionFrame) and self._span is None:
            # The text can arrive before the turn is declared over.
            self._early_transcript_ns = timestamp_ns
        if isinstance(frame, UserStoppedSpeakingFrame):
            await self._finish()
            self._index += 1
            self._span = TurnSpan(
                user_stopped_ns=timestamp_ns,
                speech_ended_ns=self._speech_end_ns,
                transcript_ns=self._early_transcript_ns,
            )
            self._speech_end_ns = None
            self._early_transcript_ns = None
            if self._pending_retrieval is not None:
                self._span.retrieval_ms = self._pending_retrieval
                self._pending_retrieval = None
            if self._pending_guard is not None:
                self._span.guard_ms = self._pending_guard
                self._pending_guard = None
            return
        span = self._span
        if span is None:
            return
        if isinstance(frame, TranscriptionFrame):
            span.transcript_ns = timestamp_ns
            span.user_text = frame.text
        elif isinstance(frame, LLMContextUserTurnFrame):
            span.turn_decided_ns = timestamp_ns
        elif isinstance(frame, MetricsFrame):
            _apply_metrics(span, frame)
        elif isinstance(frame, BotStartedSpeakingFrame):
            span.bot_started_ns = timestamp_ns
        elif isinstance(frame, BotStoppedSpeakingFrame):
            await self._finish()

    def _notice_for(self, frame: Frame) -> None:
        """Voice errors, and the first time the bot's voice starts, go on the journey."""
        notify = self.on_notice
        if notify is None:
            return
        if isinstance(frame, ErrorFrame):
            notify("voice.error", {"message": str(frame.error)[:300], "fatal": frame.fatal})
        elif isinstance(frame, TTSStartedFrame) and "bot.tts_started" not in self._seen_notices:
            self._seen_notices.add("bot.tts_started")
            notify("bot.tts_started", {})
        elif (
            isinstance(frame, BotStartedSpeakingFrame)
            and "bot.first_audio" not in self._seen_notices
        ):
            self._seen_notices.add("bot.first_audio")
            notify("bot.first_audio", {})

    def note_retrieval(self, latency_ms: float) -> None:
        """Lookup time for the reply that is in progress, or the next one."""
        if latency_ms < 0:
            return
        if self._span is None:
            self._pending_retrieval = latency_ms
            return
        self._span.retrieval_ms = latency_ms

    def note_guard(self, latency_ms: float) -> None:
        """Time spent checking sentences for the reply in progress, or the next one."""
        if latency_ms < 0:
            return
        if self._span is None:
            self._pending_guard = (self._pending_guard or 0) + latency_ms
            return
        self._span.guard_ms = (self._span.guard_ms or 0) + latency_ms

    async def close(self) -> None:
        """Record the reply in progress when the call ends mid-turn."""
        await self._finish()

    async def _finish(self) -> None:
        span = self._span
        self._span = None
        if span is None or span.user_stopped_ns is None:
            return
        metrics = to_metrics(span)
        self.completed.append(metrics)
        await self.sink.offer(
            {
                "kind": "turn",
                "type": "turn.assistant_completed",
                "call_id": self.call_id,
                "index": self._index,
                "text": span.user_text or "(turn)",
                "metrics": metrics.model_dump(mode="json"),
            }
        )


def _apply_metrics(span: TurnSpan, frame: MetricsFrame) -> None:
    for item in frame.data:
        if isinstance(item, TTFBMetricsData):
            _set_first_byte(span, item.processor, item.value)
        elif isinstance(item, TTFAMetricsData):
            if span.tts_ttfb_ms is None and item.ttfb >= 0:
                span.tts_ttfb_ms = item.ttfb * 1000
        elif isinstance(item, TTFATMetricsData):
            if span.llm_ttft_ms is None and item.ttfb >= 0:
                span.llm_ttft_ms = item.ttfb * 1000
        elif isinstance(item, LLMUsageMetricsData):
            span.llm_input_tokens = item.value.prompt_tokens
            span.llm_output_tokens = item.value.completion_tokens
        elif isinstance(item, TTSUsageMetricsData):
            span.tts_chars = int(item.value)


def _set_first_byte(span: TurnSpan, processor: str, seconds: float) -> None:
    if seconds < 0:
        return
    millis = seconds * 1000
    if "tts" in processor.casefold():
        if span.tts_ttfb_ms is None:
            span.tts_ttfb_ms = millis
        return
    if span.llm_ttft_ms is None:
        span.llm_ttft_ms = millis
