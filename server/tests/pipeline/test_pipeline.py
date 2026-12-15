"""Pipeline order and a frame-level barge-in with fake STT, LLM, and TTS."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    Frame,
    InterruptionFrame,
    LLMTextFrame,
    TranscriptionFrame,
    TTSAudioRawFrame,
    TTSStartedFrame,
    TTSTextFrame,
)
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMAssistantAggregator,
    LLMUserAggregator,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.processors.frameworks.rtvi import RTVIObserver, RTVIProcessor
from pipecat.turns.user_stop.speech_timeout_user_turn_stop_strategy import (
    SpeechTimeoutUserTurnStopStrategy,
)
from pipecat.turns.user_stop.turn_analyzer_user_turn_stop_strategy import (
    TurnAnalyzerUserTurnStopStrategy,
)
from pipecat.utils.text.base_text_aggregator import TextType

import cardagent.pipeline.builder as builder_module
from cardagent.config import Settings
from cardagent.contracts.call_schema import EndReason, EvalStatus
from cardagent.pipeline.bot import _finalise
from cardagent.pipeline.builder import (
    build_pipeline,
    greeting_text,
    load_smart_turn_class,
    system_prompt,
)
from cardagent.pipeline.deps import stub_deps
from cardagent.pipeline.interruptions import (
    BargeInUserTurnStartStrategy,
    SpokenTextTracker,
    rewrite_assistant_message,
)
from cardagent.pipeline.lifecycle import ManualClock
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import CallStartParams


def _settings(**overrides: object) -> Settings:
    data: dict[str, object] = {"sarvam_api_key": "test-sarvam-key"}
    data.update(overrides)
    return Settings(**data)  # type: ignore[arg-type]


class FakeInput(FrameProcessor):
    pass


class FakeOutput(FrameProcessor):
    pass


class FakeSTT(FrameProcessor):
    pass


class FakeLLM(FrameProcessor):
    def __init__(self, pieces: list[str]) -> None:
        super().__init__(enable_direct_mode=True)
        self.pieces = pieces
        self.cancelled = False
        self.sent: list[str] = []
        self._release = asyncio.Event()
        self._speak_task: asyncio.Task[None] | None = None

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, InterruptionFrame):
            self.cancelled = True
            self._release.set()
            await self.push_frame(frame, direction)
            return
        if isinstance(frame, TranscriptionFrame):
            self._speak_task = asyncio.create_task(self._speak())
            return
        await self.push_frame(frame, direction)

    async def _speak(self) -> None:
        await self._emit(self.pieces[0])
        await self._release.wait()
        if self.cancelled:
            return
        for piece in self.pieces[1:]:
            await self._emit(piece)

    async def _emit(self, text: str) -> None:
        self.sent.append(text)
        await self.push_frame(LLMTextFrame(text=text))


class FakeTTS(FrameProcessor):
    def __init__(self) -> None:
        super().__init__(enable_direct_mode=True)
        self.cancelled = False
        self._push_text_frames = True
        self.spoke = False

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, InterruptionFrame):
            self.cancelled = True
            await self.push_frame(frame, direction)
            return
        if isinstance(frame, LLMTextFrame):
            await self.push_frame(TTSStartedFrame())
            await self.push_frame(
                TTSAudioRawFrame(audio=bytes(48000), sample_rate=24000, num_channels=1)
            )
            await self.push_frame(TTSTextFrame(text=frame.text, text_type=TextType.SENTENCE))
            self.spoke = True
            return
        await self.push_frame(frame, direction)


class Transport:
    def __init__(self) -> None:
        self._input = FakeInput()
        self._output = FakeOutput()

    def input(self) -> FakeInput:
        return self._input

    def output(self) -> FakeOutput:
        return self._output


def test_smart_turn_class_is_v3() -> None:
    assert load_smart_turn_class().__name__ == "LocalSmartTurnAnalyzerV3"


def test_pipeline_order_and_prompt(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.setattr(builder_module, "build_vad", lambda settings: object())
    monkeypatch.setattr(builder_module, "build_turn_analyzer", lambda settings: object())
    deps = stub_deps()
    settings = _settings()
    bundle = build_pipeline(
        transport=Transport(),
        stt=FakeSTT(),
        llm=FakeLLM(["unused"]),
        tts=FakeTTS(),
        settings=settings,
        deps=deps,
        call_id=uuid7(),
    )
    names = [type(processor).__name__ for processor in bundle.processors]
    assert names == [
        "FakeInput",
        "RTVIProcessor",
        "FakeSTT",
        "LLMUserAggregator",
        "FakeLLM",
        "FakeTTS",
        "SpokenTextTracker",
        "FakeOutput",
        "LLMAssistantAggregator",
    ]
    assert isinstance(bundle.rtvi, RTVIProcessor)
    assert isinstance(bundle.observers[0], RTVIObserver)
    assert isinstance(bundle.user_aggregator, LLMUserAggregator)
    assert isinstance(bundle.assistant_aggregator, LLMAssistantAggregator)
    strategy = bundle.user_aggregator._params.user_turn_strategies
    assert isinstance(strategy.start[0], BargeInUserTurnStartStrategy)
    assert isinstance(strategy.stop[0], TurnAnalyzerUserTurnStopStrategy)
    assert bundle.params.enable_metrics is True
    assert bundle.params.enable_usage_metrics is True
    system = bundle.context.messages[0]
    assert isinstance(system, dict)
    content = str(system["content"])
    assert content.startswith("You are Dhwani, a friendly HDFC Bank credit card assistant")
    assert system_prompt(deps.catalog).split("\n", 1)[1] in content
    # Short opener: hello, who is calling, how are you. Nothing else until they reply.
    assert len(greeting_text().split()) <= 14
    assert greeting_text().endswith("?")


def test_vad_mode_skips_smart_turn(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.setattr(builder_module, "build_vad", lambda settings: object())

    def fail_turn(settings: Settings) -> object:
        raise AssertionError("smart turn should not be built")

    monkeypatch.setattr(builder_module, "build_turn_analyzer", fail_turn)
    bundle = build_pipeline(
        transport=Transport(),
        stt=FakeSTT(),
        llm=FakeLLM(["unused"]),
        tts=FakeTTS(),
        settings=_settings(turn_mode="vad", user_speech_timeout_secs=1.5),
        deps=stub_deps(),
        call_id=uuid7(),
    )
    strategy = bundle.user_aggregator._params.user_turn_strategies
    assert isinstance(strategy.stop[0], SpeechTimeoutUserTurnStopStrategy)
    assert strategy.stop[0]._user_speech_timeout == 1.5  # not tied to the 0.2 s VAD stop


async def test_interruption_cancels_tts_and_truncates_context() -> None:
    clock = ManualClock(start=10.0)
    context = LLMContext(messages=[{"role": "system", "content": "sys"}])
    context.add_message(
        {
            "role": "assistant",
            "content": "Hello there friend. The annual fee is four hundred.",
        }
    )
    llm = FakeLLM(["Hello there friend.", "The annual fee is four hundred."])
    tts = FakeTTS()
    tracker = SpokenTextTracker(
        context,
        word_timestamps=False,
        call_id=uuid7(),
        clock=clock,
    )
    llm.link(tts)
    tts.link(tracker)
    await llm.queue_frame(
        TranscriptionFrame(text="tell me the fee", user_id="visitor", timestamp="t0")
    )
    for _ in range(20):
        if tts.spoke:
            break
        await asyncio.sleep(0)
    assert tts.spoke
    await llm.queue_frame(BotStartedSpeakingFrame())
    clock.advance(0.4)
    await llm.queue_frame(InterruptionFrame())
    await asyncio.sleep(0)
    assert llm.cancelled
    assert tts.cancelled
    assert llm.sent == ["Hello there friend."]
    message = context.messages[-1]
    assert isinstance(message, dict)
    assert message["content"] == "Hello"
    assert tracker.events[0]["spoken_text"] == "Hello"
    assert "there friend." in tracker.events[0]["unspoken_text"]


def test_side_effect_tools_are_kept() -> None:
    from cardagent.pipeline.interruptions import cancel_on_interruption

    assert cancel_on_interruption("capture_lead") is False
    assert cancel_on_interruption("schedule_callback") is False
    assert cancel_on_interruption("search_faq") is True
    context = LLMContext(
        messages=[
            {"role": "assistant", "tool_calls": [{"id": "1"}], "content": ""},
            {"role": "assistant", "content": "The fee is four hundred."},
        ]
    )
    rewrite_assistant_message(context, "The fee")
    assert context.messages[0].get("tool_calls")  # type: ignore[union-attr]
    assert context.messages[1]["content"] == "The fee"  # type: ignore[index]


async def test_finalise_marks_eval_pending() -> None:
    deps = stub_deps()
    params = CallStartParams(
        call_id=uuid7(),
        visitor_id=uuid7(),
        phone_e164="+919876543210",
        persona_id=None,
        client_tz="Asia/Kolkata",
        remote_ip_hash="ab" * 32,
    )
    await _finalise(
        params,
        _settings(),
        deps,
        datetime.now(UTC),
        EndReason.user_hangup,
    )
    assert deps.memory.calls[0].eval_status is EvalStatus.pending
    assert deps.telemetry.events[0]["name"] == "call.finalised"
