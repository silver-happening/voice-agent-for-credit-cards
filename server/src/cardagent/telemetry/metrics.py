"""Turn the clock readings for one reply into milliseconds."""

from __future__ import annotations

from dataclasses import dataclass

from cardagent.contracts.turn_metrics_schema import TurnMetrics

_NS_PER_MS = 1_000_000


@dataclass
class TurnSpan:
    """Nanosecond marks for one reply. Missing marks stay unset."""

    speech_ended_ns: int | None = None
    user_stopped_ns: int | None = None
    turn_decided_ns: int | None = None
    transcript_ns: int | None = None
    retrieval_ms: float | None = None
    llm_ttft_ms: float | None = None
    tts_ttfb_ms: float | None = None
    guard_ms: float | None = None
    bot_started_ns: int | None = None
    llm_input_tokens: int | None = None
    llm_output_tokens: int | None = None
    tts_chars: int | None = None
    user_text: str = ""


def elapsed_ms(start_ns: int | None, end_ns: int | None) -> float | None:
    """Milliseconds from ``start_ns`` to ``end_ns``. A backwards pair is ignored."""
    if start_ns is None or end_ns is None or end_ns < start_ns:
        return None
    return (end_ns - start_ns) / _NS_PER_MS


def to_metrics(span: TurnSpan) -> TurnMetrics:
    """The durations for this reply. ``guard_ms`` is set when a sentence was checked."""
    # The caller stopped talking at ``speech_ended_ns`` (VAD). The turn is only
    # declared over at ``user_stopped_ns``, so that gap is the end-of-turn wait.
    start = span.speech_ended_ns if span.speech_ended_ns is not None else span.user_stopped_ns
    return TurnMetrics(
        eou_ms=(
            elapsed_ms(span.speech_ended_ns, span.user_stopped_ns)
            if span.speech_ended_ns is not None
            else elapsed_ms(span.user_stopped_ns, span.turn_decided_ns)
        ),
        stt_final_ms=elapsed_ms(start, span.transcript_ns),
        retrieval_ms=span.retrieval_ms,
        llm_ttft_ms=span.llm_ttft_ms,
        tts_ttfb_ms=span.tts_ttfb_ms,
        guard_ms=span.guard_ms,
        voice_to_voice_ms=elapsed_ms(start, span.bot_started_ns),
        llm_input_tokens=span.llm_input_tokens,
        llm_output_tokens=span.llm_output_tokens,
        tts_chars=span.tts_chars,
    )
