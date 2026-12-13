"""Assemble the per-call Pipecat pipeline.

Pipecat 1.18 reads VAD from ``LLMUserAggregatorParams.vad_analyzer`` and turn
detection from the user-turn stop strategy. ``TransportParams`` no longer
accepts ``vad_analyzer`` or ``turn_analyzer``, so those objects live here.
``PipelineParams`` likewise has no ``allow_interruptions``; barge-in is the
user-turn start strategy.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.processors.frameworks.rtvi import RTVIObserver, RTVIProcessor
from pipecat.turns.user_stop.speech_timeout_user_turn_stop_strategy import (
    SpeechTimeoutUserTurnStopStrategy,
)
from pipecat.turns.user_stop.turn_analyzer_user_turn_stop_strategy import (
    TurnAnalyzerUserTurnStopStrategy,
)
from pipecat.turns.user_turn_strategies import UserTurnStrategies

from cardagent.config import Settings
from cardagent.knowledge.catalog import Catalog
from cardagent.knowledge.compliance import rules_and_exits_prompt
from cardagent.pipeline.deps import BotDeps
from cardagent.pipeline.interruptions import (
    BargeInUserTurnStartStrategy,
    SpokenTextTracker,
    tts_emits_word_timestamps,
)

AUDIO_IN_RATE = 16000
AUDIO_OUT_RATE = 24000


def system_prompt(catalog: Catalog) -> str:
    """Dhwani's instructions plus the figures she is allowed to say."""
    intro = (
        "You are Dhwani, a friendly HDFC Bank credit card assistant. "
        "This is a concept prototype for HDFC Bank, not a live HDFC service. "
        "Speak Hinglish: pure English gets English, and Hindi or Hinglish gets Hinglish. "
        "Use only the catalog figures below. If a figure is not published, say a "
        "specialist will confirm it. Never invent a fee, a limit, or a waiver. "
        "Never say the caller is approved. Never collect PAN, Aadhaar, a card number, "
        "CVV, or OTP. Do not sell a second card to someone who already holds an HDFC "
        "credit card. Answer a service request without a sales pitch. Known profile "
        "fields are already on the screen, so do not ask for them again.\n\n"
        "Passing a request on: some things cannot be finished on this call. Use "
        "forward_request for a credit limit question, an eligibility check you cannot "
        "decide, an upgrade or second-card request, a service request, a complaint, a "
        "figure that is not published, a fee waiver, a request for a person, or a "
        "privacy request. A card application uses capture_lead and a callback uses "
        "schedule_callback. You already have the caller's phone number: never ask for "
        "it and never read it back. You may ask for an email so the list of documents "
        "can be sent. Ask whether it is fine to be contacted before you forward. Never "
        "state or hint at a credit limit, an approval, or a date. After you forward, "
        "say in one sentence that a specialist will contact them, then ask if there is "
        "anything else. Forward each request once.\n\n"
    )
    return intro + rules_and_exits_prompt() + catalog.compact_prompt()


def greeting_text() -> str:
    """Pre-written greeting. It is spoken by TTS and is not an LLM call.

    It names the recording and asks consent. It does not ask to build a profile.
    """
    return (
        "Namaste, main Dhwani hoon, HDFC Bank credit cards ki assistant. "
        "Yeh call quality aur training ke liye record ho sakti hai. "
        "Aap kabhi bhi recording band karne ko keh sakte hain. "
        "Bataiye, main aapki kaise madad karun?"
    )


def load_smart_turn_class() -> type[Any]:
    """The Smart Turn class shipped with Pipecat 1.18."""
    from pipecat.audio.turn.smart_turn.local_smart_turn_v3 import LocalSmartTurnAnalyzerV3

    return LocalSmartTurnAnalyzerV3


def build_vad(settings: Settings) -> SileroVADAnalyzer:
    """Silero VAD. ``stop_secs`` is ``VAD_STOP_SECS``."""
    return SileroVADAnalyzer(params=VADParams(stop_secs=settings.vad_stop_secs))


def build_turn_analyzer(settings: Settings) -> Any:
    """Local Smart Turn v3 when ``TURN_MODE=smart_turn``."""
    if settings.turn_mode != "smart_turn":
        return None
    turn_cls = load_smart_turn_class()
    return turn_cls()


def _stop_strategies(settings: Settings) -> list[Any]:
    if settings.turn_mode == "smart_turn":
        return [
            TurnAnalyzerUserTurnStopStrategy(turn_analyzer=build_turn_analyzer(settings)),
        ]
    return [
        SpeechTimeoutUserTurnStopStrategy(user_speech_timeout=settings.vad_stop_secs),
    ]


def _as_processor(value: Any) -> FrameProcessor | None:
    if isinstance(value, FrameProcessor):
        return value
    return None


@dataclass
class PipelineBundle:
    """The pipeline plus the pieces ``run_bot`` still has to wire."""

    pipeline: Pipeline
    processors: list[FrameProcessor]
    context: LLMContext
    rtvi: RTVIProcessor
    observers: list[Any]
    params: PipelineParams
    tracker: SpokenTextTracker
    user_aggregator: Any
    assistant_aggregator: Any


def pipeline_params() -> PipelineParams:
    """Metrics on. Interruptions are configured on the turn strategy, not here."""
    kwargs: dict[str, Any] = {
        "enable_metrics": True,
        "enable_usage_metrics": True,
        "audio_in_sample_rate": AUDIO_IN_RATE,
        "audio_out_sample_rate": AUDIO_OUT_RATE,
    }
    if "allow_interruptions" in PipelineParams.model_fields:
        kwargs["allow_interruptions"] = True
    return PipelineParams(**kwargs)


def build_pipeline(
    *,
    transport: Any,
    stt: FrameProcessor,
    llm: FrameProcessor,
    tts: FrameProcessor,
    settings: Settings,
    deps: BotDeps,
    call_id: str,
    context: LLMContext | None = None,
    tracker_clock: Any = None,
) -> PipelineBundle:
    """Pipeline order from C06. Optional guards and retrieval are inserted only
    when the dependency actually provides a frame processor.
    """
    llm_context = context or LLMContext(
        messages=[{"role": "system", "content": system_prompt(deps.catalog)}]
    )
    user_params = LLMUserAggregatorParams(
        user_turn_strategies=UserTurnStrategies(
            start=[BargeInUserTurnStartStrategy(min_words=settings.interrupt_min_words)],
            stop=_stop_strategies(settings),
        ),
        vad_analyzer=build_vad(settings),
    )
    pair = LLMContextAggregatorPair(llm_context, user_params=user_params)
    user_aggregator = pair.user()
    assistant_aggregator = pair.assistant()
    rtvi = RTVIProcessor()
    tracker = SpokenTextTracker(
        llm_context,
        word_timestamps=tts_emits_word_timestamps(tts),
        call_id=call_id,
        clock=tracker_clock,
        on_interrupted=_telemetry_interrupt(deps),
    )
    processors: list[FrameProcessor] = [
        transport.input(),
        rtvi,
        stt,
    ]
    guard_in = _as_processor(getattr(deps.guards, "input_processor", None))
    if guard_in is not None:
        processors.append(guard_in)
    processors.append(user_aggregator)
    retriever = _as_processor(getattr(deps.retriever, "processor", None))
    if retriever is not None:
        processors.append(retriever)
    processors.append(llm)
    guard_out = _as_processor(getattr(deps.guards, "output_processor", None))
    if guard_out is not None:
        processors.append(guard_out)
    processors.append(tts)
    processors.append(tracker)
    processors.append(transport.output())
    processors.append(assistant_aggregator)
    observers: list[Any] = [RTVIObserver(rtvi)]
    telemetry_observer = getattr(deps.telemetry, "observer", None)
    if telemetry_observer is not None and not isinstance(telemetry_observer, type):
        from pipecat.observers.base_observer import BaseObserver

        if isinstance(telemetry_observer, BaseObserver):
            observers.append(telemetry_observer)
    return PipelineBundle(
        pipeline=Pipeline(processors),
        processors=processors,
        context=llm_context,
        rtvi=rtvi,
        observers=observers,
        params=pipeline_params(),
        tracker=tracker,
        user_aggregator=user_aggregator,
        assistant_aggregator=assistant_aggregator,
    )


def _telemetry_interrupt(deps: BotDeps) -> Any:
    def emit(spoken: str, unspoken: str) -> None:
        telemetry = deps.telemetry
        emit_event = getattr(telemetry, "emit", None)
        if emit_event is not None:
            emit_event("turn.interrupted", spoken_text=spoken, unspoken_text=unspoken)

    return emit
