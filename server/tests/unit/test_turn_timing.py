"""Call timing uses the pipeline clock. These numbers are the clock, not a live call."""

from __future__ import annotations

from types import SimpleNamespace

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    BotStoppedSpeakingFrame,
    LLMContextUserTurnFrame,
    MetricsFrame,
    TranscriptionFrame,
    UserStoppedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.metrics.metrics import (
    LLMTokenUsage,
    LLMUsageMetricsData,
    TTFAMetricsData,
    TTFBMetricsData,
    TTSUsageMetricsData,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from cardagent.pipeline.bot import _start_timing, _stop_timing
from cardagent.telemetry.observer import TimingObserver
from cardagent.telemetry.sink import EventSink
from cardagent.telemetry.timing import TimingTelemetry
from cardagent.transport.signalling import CallStartParams

_MS = 1_000_000


def _transcript(text: str) -> TranscriptionFrame:
    return TranscriptionFrame(text=text, user_id="caller", timestamp="t")


async def test_one_reply_records_each_part_in_milliseconds() -> None:
    observer = TimingObserver(EventSink())
    start = 1_000_000_000
    await observer.note(UserStoppedSpeakingFrame(), start)
    observer.note_retrieval(12.5)
    await observer.note(LLMContextUserTurnFrame(text="lounge", timestamp="t"), start + 200 * _MS)
    await observer.note(_transcript("lounge access"), start + 250 * _MS)
    await observer.note(
        MetricsFrame(
            data=[
                TTFBMetricsData(processor="SarvamLLMService", value=0.18),
                TTFBMetricsData(processor="SarvamLLMService", value=0.4),
                LLMUsageMetricsData(
                    processor="SarvamLLMService",
                    value=LLMTokenUsage(prompt_tokens=11, completion_tokens=7, total_tokens=18),
                ),
            ]
        ),
        start + 480 * _MS,
    )
    await observer.note(
        MetricsFrame(
            data=[
                TTFBMetricsData(processor="SarvamTTSService", value=0.09),
                TTFAMetricsData(
                    processor="SarvamTTSService",
                    ttfa=0.2,
                    ttfb=0.5,
                    leading_silence=0.11,
                ),
                TTSUsageMetricsData(processor="SarvamTTSService", value=42),
            ]
        ),
        start + 600 * _MS,
    )
    await observer.note(BotStartedSpeakingFrame(), start + 700 * _MS)
    await observer.note(BotStoppedSpeakingFrame(), start + 900 * _MS)

    metrics = observer.completed[0]
    assert metrics.eou_ms == 200
    assert metrics.stt_final_ms == 250
    assert metrics.retrieval_ms == 12.5
    assert metrics.llm_ttft_ms == 180
    assert metrics.tts_ttfb_ms == 90
    assert metrics.voice_to_voice_ms == 700
    assert metrics.guard_ms is None
    assert metrics.llm_input_tokens == 11
    assert metrics.llm_output_tokens == 7
    assert metrics.tts_chars == 42


async def test_the_wait_for_the_turn_to_end_counts_from_when_speech_stopped() -> None:
    observer = TimingObserver(EventSink())
    start = 5_000_000_000
    await observer.note(VADUserStoppedSpeakingFrame(stop_secs=0.2), start + 200 * _MS)
    await observer.note(_transcript("lounge access"), start + 400 * _MS)
    await observer.note(UserStoppedSpeakingFrame(), start + 700 * _MS)
    await observer.note(BotStartedSpeakingFrame(), start + 1500 * _MS)
    await observer.note(BotStoppedSpeakingFrame(), start + 2000 * _MS)
    metrics = observer.completed[0]
    assert metrics.eou_ms == 700
    assert metrics.stt_final_ms == 400
    assert metrics.voice_to_voice_ms == 1500


async def test_a_backwards_span_is_left_unset() -> None:
    observer = TimingObserver(EventSink())
    await observer.note(UserStoppedSpeakingFrame(), 500)
    await observer.note(_transcript("hello"), 100)
    await observer.note(BotStoppedSpeakingFrame(), 600)
    metrics = observer.completed[0]
    assert metrics.stt_final_ms is None
    assert metrics.voice_to_voice_ms is None
    assert metrics.eou_ms is None


async def test_a_repeated_push_is_ignored() -> None:
    observer = TimingObserver(EventSink())
    frame = UserStoppedSpeakingFrame()
    pushed = FramePushed(
        source=object(),
        destination=object(),
        frame=frame,
        direction=FrameDirection.DOWNSTREAM,
        timestamp=10,
        first_push=False,
    )
    await observer.on_push_frame(pushed)
    assert observer.completed == []


async def test_lookup_time_arriving_early_waits_for_the_reply() -> None:
    timing = TimingTelemetry()
    timing.emit("retrieval.done", latency_ms=8, chunk_ids=["chunk-1"], speculative_hit=True)
    await timing.observer.note(UserStoppedSpeakingFrame(), 0)
    await timing.observer.note(BotStoppedSpeakingFrame(), _MS)
    assert timing.observer.completed[0].retrieval_ms == 8
    assert timing.events[0]["name"] == "retrieval.done"


async def test_fifty_events_flush_and_a_full_queue_keeps_the_timing() -> None:
    written: list[list[dict[str, object]]] = []

    async def write(batch: list[dict[str, object]]) -> None:
        written.append(list(batch))

    sink = EventSink(write, capacity=200, flush_size=50)
    for index in range(49):
        await sink.offer({"type": "turn.assistant_completed", "n": index})
    assert written == []
    await sink.offer({"type": "turn.assistant_completed", "n": 49})
    assert len(written) == 1
    assert len(written[0]) == 50

    tight = EventSink(write, capacity=2, flush_size=50)
    await tight.offer({"type": "turn.assistant_started", "n": 1})
    await tight.offer({"type": "turn.assistant_started", "n": 2})
    await tight.offer({"type": "turn.assistant_started", "n": 3})
    await tight.offer({"type": "turn.assistant_completed", "n": 4})
    assert tight.dropped == 2
    await tight.flush()
    kept = written[-1]
    assert [item["n"] for item in kept] == [2, 4]


async def test_stop_keeps_the_reply_when_storage_is_down() -> None:
    timing = TimingTelemetry()

    def down() -> None:
        raise RuntimeError("postgres is down")

    timing.bind("01900000-0000-7000-8000-000000000001", down)  # type: ignore[arg-type]
    await timing.observer.note(UserStoppedSpeakingFrame(), 0)
    await timing.observer.note(BotStartedSpeakingFrame(), 400 * _MS)
    await timing.stop()
    assert timing.turns[0]["metrics"]["voice_to_voice_ms"] == 400


async def test_the_call_starts_and_stops_timing() -> None:
    seen: dict[str, object] = {}

    class Clock:
        def bind(self, call_id: str, factory: object) -> None:
            seen["call_id"] = call_id
            seen["factory"] = factory

        async def start(self) -> None:
            seen["started"] = True

        async def stop(self) -> None:
            seen["stopped"] = True

    clock = Clock()
    deps = SimpleNamespace(
        telemetry=clock,
        memory=SimpleNamespace(live=SimpleNamespace(_factory="notes")),
    )
    params = CallStartParams(
        call_id="01900000-0000-7000-8000-000000000002",
        visitor_id="01900000-0000-7000-8000-000000000003",
        phone_e164="+919876543210",
        persona_id=None,
        client_tz="Asia/Kolkata",
        remote_ip_hash="hash",
    )
    await _start_timing(deps, params)  # type: ignore[arg-type]
    await _stop_timing(deps)  # type: ignore[arg-type]
    assert seen == {
        "call_id": params.call_id,
        "factory": "notes",
        "started": True,
        "stopped": True,
    }
