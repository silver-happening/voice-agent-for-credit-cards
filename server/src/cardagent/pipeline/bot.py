"""Run one call: greeting, pipeline, idle timeout, and a pending eval."""

from __future__ import annotations

import asyncio
import contextlib
from datetime import UTC, datetime
from typing import Any

import structlog
from pipecat.frames.frames import EndFrame, TTSSpeakFrame
from pipecat.pipeline.worker import PipelineWorker
from pipecat.processors.aggregators.llm_context import NOT_GIVEN, LLMContext
from pipecat.transports.base_transport import TransportParams
from pipecat.transports.smallwebrtc.transport import SmallWebRTCTransport
from pipecat.workers.runner import WorkerRunner

from cardagent.config import Settings
from cardagent.contracts.call_schema import (
    Call,
    EndReason,
    EvalStatus,
    RecordingConsent,
    StageReached,
)
from cardagent.knowledge.catalog import Catalog
from cardagent.pipeline.builder import (
    AUDIO_IN_RATE,
    AUDIO_OUT_RATE,
    build_pipeline,
    greeting_text,
    system_prompt,
)
from cardagent.pipeline.deps import BotDeps
from cardagent.pipeline.lifecycle import (
    IDLE_GOODBYE,
    IDLE_PROMPT,
    MAX_GOODBYE,
    WRAP_UP,
    CallLifecycle,
    LifecycleAction,
)
from cardagent.providers import build_llm, build_stt, build_tts
from cardagent.transport.signalling import CallStartParams

logger = structlog.get_logger("cardagent.pipeline")


def _pipeline_llm(settings: Settings) -> Any:
    """The Pipecat LLM processor.

    ``build_llm(..., fallback=True)`` may return ``FallbackLLM``, which wraps
    ``invoke`` and ``stream`` and is not a frame processor. The pipeline runs
    the primary service. The fallback wrapper stays available to non-pipeline
    callers.
    """
    return build_llm(settings, fallback=False)


def _goodbye(action: LifecycleAction) -> str | None:
    if action is LifecycleAction.prompt:
        return IDLE_PROMPT
    if action is LifecycleAction.wrap_up:
        return WRAP_UP
    if action is LifecycleAction.end_idle:
        return IDLE_GOODBYE
    if action is LifecycleAction.end_max:
        return MAX_GOODBYE
    return None


def _end_reason(action: LifecycleAction | None, lifecycle: CallLifecycle) -> EndReason:
    if lifecycle.end_reason == "idle" or action is LifecycleAction.end_idle:
        return EndReason.idle
    if lifecycle.end_reason == "timeout" or action is LifecycleAction.end_max:
        return EndReason.timeout
    if lifecycle.end_reason == "agent_end" or action is LifecycleAction.hang_up:
        return EndReason.agent_end
    return EndReason.user_hangup


def opening_context(
    catalog: Catalog,
    memory: Any,
    tools: Any,
) -> tuple[str, str, list[Any] | None]:
    """System text, spoken greeting, and the tools advertised for this call."""
    content = system_prompt(catalog)
    suffix = getattr(memory, "prompt_suffix", None)
    if callable(suffix):
        extra = suffix()
        if isinstance(extra, str) and extra:
            content = f"{content}{extra}"
    greeting = greeting_text(getattr(memory, "caller_name", None))
    schemas = None
    getter = getattr(tools, "schemas", None)
    if callable(getter):
        found = getter()
        if found:
            schemas = list(found)
    return content, greeting, schemas


GREETING_FALLBACK_SECS = 2.0


def greeting_frame(text: str) -> TTSSpeakFrame:
    """The opening line. The caller's first "hello" must not cut it off."""
    frame = TTSSpeakFrame(text=text, append_to_context=True)
    frame.interruptible = False
    return frame


async def run_bot(
    connection: Any,
    params: CallStartParams,
    settings: Settings,
    deps: BotDeps,
) -> None:
    """Speak the greeting, then run STT, the LLM, and TTS until the call ends.

    Live dependencies load notes, search, card lookup, saves, stages, timing,
    and the sentence check. Stubs leave those out. On the way out the
    call is stored with ``eval_status=pending`` when a database is connected.
    """
    started = datetime.now(UTC)
    lifecycle = CallLifecycle(
        idle_timeout_secs=settings.idle_timeout_secs,
        max_call_seconds=settings.max_call_seconds,
    )
    memory = getattr(deps, "memory", None)
    if memory is not None and hasattr(memory, "bind_settings"):
        memory.bind_settings(settings)
    if memory is not None and hasattr(memory, "load_customer"):
        await memory.load_customer(params)
    await _start_timing(deps, params)
    content, greeting, schemas = opening_context(
        deps.catalog,
        memory,
        getattr(deps, "tools", None),
    )
    context = LLMContext(
        messages=[{"role": "system", "content": content}],
        tools=schemas if schemas else NOT_GIVEN,
    )
    transport = SmallWebRTCTransport(
        webrtc_connection=connection,
        params=TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            audio_in_sample_rate=AUDIO_IN_RATE,
            audio_out_sample_rate=AUDIO_OUT_RATE,
        ),
    )
    bundle = build_pipeline(
        transport=transport,
        stt=build_stt(settings),
        llm=_pipeline_llm(settings),
        tts=build_tts(settings),
        settings=settings,
        deps=deps,
        call_id=params.call_id,
        context=context,
    )
    bundle.tracker.on_user_activity = lifecycle.note_user_activity
    bundle.tracker.on_user_speaking = lifecycle.note_user_speaking
    bundle.tracker.on_user_turn_ended = lifecycle.note_user_turn_ended
    bundle.tracker.on_bot_audio = lifecycle.note_bot_audio
    bundle.tracker.on_bot_stopped = lifecycle.note_bot_stopped
    tools = getattr(deps, "tools", None)
    if tools is not None and hasattr(tools, "on_end_call"):
        tools.on_end_call = lifecycle.request_hangup

    worker = PipelineWorker(
        bundle.pipeline,
        params=bundle.params,
        observers=bundle.observers,
        idle_timeout_secs=None,
        cancel_on_idle_timeout=False,
        conversation_id=params.call_id,
    )

    async def speak(action: LifecycleAction) -> None:
        text = _goodbye(action)
        if text:
            frame = TTSSpeakFrame(text=text, append_to_context=True)
            if action in {LifecycleAction.end_idle, LifecycleAction.end_max}:
                frame.interruptible = False
            await worker.queue_frames([frame])
        if action in {LifecycleAction.end_idle, LifecycleAction.end_max, LifecycleAction.hang_up}:
            await worker.queue_frames([EndFrame()])

    greeted = False

    async def greet(trigger: str) -> None:
        # Greeting is pre-written text. It is not an LLM turn. Said once per call.
        nonlocal greeted
        if greeted:
            return
        greeted = True
        logger.info("greeting", call_id=params.call_id, trigger=trigger)
        emit = getattr(getattr(deps, "telemetry", None), "emit", None)
        if callable(emit):
            emit("greeting.queued", trigger=trigger)
        await worker.queue_frames([greeting_frame(greeting)])

    @bundle.rtvi.event_handler("on_client_ready")  # type: ignore[untyped-decorator]
    async def _on_client_ready(rtvi: Any) -> None:
        # The browser sends this when the caller presses Start and the media path is up.
        await rtvi.set_bot_ready()
        await greet("client_ready")

    def note_said(role: str, message: Any) -> None:
        text = (getattr(message, "content", None) or "").strip()
        keep = getattr(getattr(deps, "memory", None), "note_caller_line", None)
        if role == "user" and text and callable(keep):
            keep(text)
        emit_said = getattr(getattr(deps, "telemetry", None), "emit", None)
        if text and callable(emit_said):
            emit_said(
                "utterance",
                role=role,
                text=text,
                interrupted=bool(getattr(message, "interrupted", False)),
            )

    @bundle.user_aggregator.event_handler("on_user_turn_stopped")  # type: ignore[untyped-decorator]
    async def _on_user_said(_aggregator: Any, _strategy: Any, message: Any) -> None:
        note_said("user", message)

    @bundle.assistant_aggregator.event_handler("on_assistant_turn_stopped")  # type: ignore[untyped-decorator]
    async def _on_assistant_said(_aggregator: Any, message: Any) -> None:
        note_said("assistant", message)

    @transport.event_handler("on_client_connected")  # type: ignore[untyped-decorator]
    async def _on_connected(_transport: Any, _client: Any) -> None:
        # Fallback: greet anyway if the browser never reports ready.
        await asyncio.sleep(GREETING_FALLBACK_SECS)
        await greet("connected_fallback")

    @transport.event_handler("on_client_disconnected")  # type: ignore[untyped-decorator]
    async def _on_disconnected(_transport: Any, _client: Any) -> None:
        # The caller hung up or closed the tab: stop the pipeline, mic and all.
        logger.info("client disconnected", call_id=params.call_id)
        await worker.cancel(reason="client disconnected")

    flow_factory = getattr(deps, "flow_factory", None)
    if flow_factory is not None and hasattr(flow_factory, "build"):
        flow_factory.build(params)

    runner = WorkerRunner()
    await runner.add_workers(worker)
    watch = asyncio.create_task(lifecycle.watch(speak))
    try:
        await runner.run()
    finally:
        watch.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await watch
        await _stop_timing(deps)
        end_action = _action_from_reason(lifecycle.end_reason)
        await _finalise(params, settings, deps, started, _end_reason(end_action, lifecycle))


async def _start_timing(deps: BotDeps, params: CallStartParams) -> None:
    telemetry = getattr(deps, "telemetry", None)
    bind = getattr(telemetry, "bind", None)
    if not callable(bind):
        return
    factory = None
    memory = getattr(deps, "memory", None)
    live = getattr(memory, "live", None)
    if live is not None:
        factory = getattr(live, "_factory", None)
    bind(params.call_id, factory)
    starter = getattr(telemetry, "start", None)
    if callable(starter):
        await starter()


async def _stop_timing(deps: BotDeps) -> None:
    telemetry = getattr(deps, "telemetry", None)
    stopper = getattr(telemetry, "stop", None)
    if callable(stopper):
        await stopper()


def _action_from_reason(reason: str | None) -> LifecycleAction | None:
    if reason == "idle":
        return LifecycleAction.end_idle
    if reason == "timeout":
        return LifecycleAction.end_max
    return None


async def _finalise(
    params: CallStartParams,
    settings: Settings,
    deps: BotDeps,
    started: datetime,
    end_reason: EndReason,
) -> None:
    ended = datetime.now(UTC)
    call = Call(
        call_id=params.call_id,
        customer_id=None,
        visitor_id=params.visitor_id,
        started_at=started,
        ended_at=ended,
        end_reason=end_reason,
        recommended_card_ids=[],
        stage_reached=StageReached.greeting,
        recording_consent=RecordingConsent.unknown,
        recording_path=None,
        llm_provider=settings.llm_provider,
        llm_model=settings.llm_model,
        stt_provider=settings.stt_provider,
        tts_provider=settings.tts_provider,
        eval_status=EvalStatus.pending,
    )
    logger.info(
        "call finalised",
        call_id=params.call_id,
        end_reason=end_reason.value,
        eval_status=call.eval_status.value,
    )
    memory = getattr(deps, "memory", None)
    if memory is not None and hasattr(memory, "finalise_call"):
        await memory.finalise_call(call)
    telemetry = getattr(deps, "telemetry", None)
    if telemetry is not None and hasattr(telemetry, "emit"):
        telemetry.emit("call.finalised", call_id=params.call_id, eval_status="pending")
