"""Barge-in policy and spoken-text truncation.

Pipecat 1.18 starts a user turn from strategies on the user aggregator, not
from ``PipelineParams.allow_interruptions`` (that field is gone). A turn
starts while Dhwani is speaking only after ``INTERRUPT_MIN_WORDS`` of
transcript or more than 600 ms of VAD speech. The first 300 ms of bot audio
is ignored unless STT confidence is at least 0.8, so speaker echo does not
cut her off.

Sarvam's TTS service is an ``InterruptibleTTSService`` and does not emit word
timestamps. The fallback keeps sentences whose audio finished playing, plus a
prefix of the current sentence estimated from playback time against that
sentence's audio length.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import structlog
from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    BotStoppedSpeakingFrame,
    Frame,
    InterimTranscriptionFrame,
    InterruptionFrame,
    TranscriptionFrame,
    TTSAudioRawFrame,
    TTSStartedFrame,
    TTSTextFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.turns.user_start.base_user_turn_start_strategy import BaseUserTurnStartStrategy
from pipecat.utils.text.word_count import count_spoken_words

VAD_INTERRUPT_SECS = 0.6
ECHO_GUARD_SECS = 0.3
STT_CONFIDENCE_FLOOR = 0.8

# Tools whose work must stay in the context when the caller interrupts.
SIDE_EFFECT_TOOLS = frozenset(
    {
        "capture_lead",
        "schedule_callback",
        "update_customer_profile",
        "set_consent",
        "end_call",
        "move_stage",
    }
)


def cancel_on_interruption(tool_name: str) -> bool:
    """Side-effect tools keep running. Everything else is cancelled."""
    return tool_name not in SIDE_EFFECT_TOOLS


def tts_emits_word_timestamps(service: object) -> bool:
    """True when the service pushes one text frame per spoken word.

    Pipecat leaves ``_push_text_frames`` true for services that have no word
    timestamps and push the whole sentence after synthesis. Sarvam does that.
    """
    return getattr(service, "_push_text_frames", True) is False


def transcript_confidence(frame: TranscriptionFrame | InterimTranscriptionFrame) -> float | None:
    result = getattr(frame, "result", None)
    if not isinstance(result, dict):
        return None
    value = result.get("confidence")
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value)


def should_interrupt(
    *,
    bot_speaking: bool,
    word_count: int,
    min_words: int,
    vad_speech_secs: float,
    secs_into_bot_speech: float | None,
    stt_confidence: float | None,
    from_vad: bool,
) -> bool:
    """Whether this speech should cut Dhwani off.

    Backchannels such as "uh-huh" or "okay" are one word and shorter than
    600 ms, so they do not interrupt. A real interruption is two or more
    words, or VAD speech longer than 600 ms.
    """
    if not bot_speaking:
        return False
    in_echo = secs_into_bot_speech is not None and secs_into_bot_speech < ECHO_GUARD_SECS
    confident = stt_confidence is not None and stt_confidence >= STT_CONFIDENCE_FLOOR
    if in_echo and not confident:
        return False
    if from_vad:
        return vad_speech_secs > VAD_INTERRUPT_SECS
    return word_count >= min_words


@dataclass(frozen=True, slots=True)
class SentenceAudio:
    """One synthesised sentence and how long its audio is."""

    text: str
    audio_secs: float


def _split_prefix(text: str, ratio: float) -> tuple[str, str]:
    words = text.split()
    if not words:
        return "", ""
    if ratio >= 1:
        return text, ""
    if ratio <= 0:
        return "", text
    keep = int(len(words) * ratio)
    spoken = " ".join(words[:keep])
    unspoken = " ".join(words[keep:])
    return spoken, unspoken


def truncate_spoken(
    sentences: list[SentenceAudio],
    played_secs: float,
) -> tuple[str, str]:
    """Keep finished sentences plus a time-based prefix of the current one."""
    spoken: list[str] = []
    unspoken: list[str] = []
    remaining = max(0.0, played_secs)
    for index, sentence in enumerate(sentences):
        duration = sentence.audio_secs
        if duration <= 0 or remaining <= 0:
            unspoken.append(sentence.text)
            unspoken.extend(item.text for item in sentences[index + 1 :])
            break
        if remaining + 1e-3 >= duration:
            spoken.append(sentence.text)
            remaining -= duration
            continue
        prefix, rest = _split_prefix(sentence.text, remaining / duration)
        if prefix:
            spoken.append(prefix)
        if rest:
            unspoken.append(rest)
        unspoken.extend(item.text for item in sentences[index + 1 :])
        break
    return " ".join(part for part in spoken if part), " ".join(part for part in unspoken if part)


def rewrite_assistant_message(context: LLMContext, spoken: str) -> None:
    """Leave only the words that were actually played in the assistant message.

    Tool-call messages are left in place so a side-effect tool result survives.
    """
    messages = context.messages
    for index in range(len(messages) - 1, -1, -1):
        message = messages[index]
        if not isinstance(message, dict) or message.get("role") != "assistant":
            continue
        if message.get("tool_calls"):
            continue
        if spoken:
            message["content"] = spoken
        else:
            del messages[index]
        return
    if spoken:
        context.add_message({"role": "assistant", "content": spoken})


class BargeInUserTurnStartStrategy(BaseUserTurnStartStrategy):  # type: ignore[no-untyped-call]
    """Min-words transcript, or 600 ms of VAD, before cutting the bot off."""

    def __init__(
        self,
        *,
        min_words: int,
        clock: Callable[[], float] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(enable_interruptions=True, **kwargs)
        self._min_words = min_words
        self._clock = clock or time.monotonic
        self._bot_speaking = False
        self._bot_started_at = 0.0
        self._vad_started_at: float | None = None
        self._hold_task: asyncio.Task[None] | None = None

    async def process_frame(self, frame: Frame) -> None:
        if isinstance(frame, BotStartedSpeakingFrame):
            self._bot_speaking = True
            self._bot_started_at = self._clock()
            self._cancel_hold()
        elif isinstance(frame, BotStoppedSpeakingFrame):
            self._bot_speaking = False
            self._cancel_hold()
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            self._vad_started_at = None
            self._cancel_hold()
        elif isinstance(frame, VADUserStartedSpeakingFrame):
            await self._on_vad_start()
        elif isinstance(frame, TranscriptionFrame | InterimTranscriptionFrame):
            await self._on_transcript(frame)

    async def _on_vad_start(self) -> None:
        now = self._clock()
        self._vad_started_at = now
        if not self._bot_speaking:
            await self.report_user_turn_started()
            return
        into = now - self._bot_started_at
        if not should_interrupt(
            bot_speaking=True,
            word_count=0,
            min_words=self._min_words,
            vad_speech_secs=0.0,
            secs_into_bot_speech=into,
            stt_confidence=None,
            from_vad=True,
        ):
            # Inside the echo window, or not yet 600 ms. Arm the hold only
            # once the echo window has passed.
            if into >= ECHO_GUARD_SECS:
                self._arm_hold()
            return
        await self.report_user_turn_started()

    async def _on_transcript(self, frame: TranscriptionFrame | InterimTranscriptionFrame) -> None:
        words = count_spoken_words(frame.text)
        confidence = transcript_confidence(frame)
        into = (self._clock() - self._bot_started_at) if self._bot_speaking else None
        if not self._bot_speaking:
            if words >= 1:
                await self.report_user_turn_started()
            return
        if should_interrupt(
            bot_speaking=True,
            word_count=words,
            min_words=self._min_words,
            vad_speech_secs=0.0,
            secs_into_bot_speech=into,
            stt_confidence=confidence,
            from_vad=False,
        ):
            await self.report_user_turn_started()
            return
        await self.trigger_reset_aggregation()  # type: ignore[no-untyped-call]

    def _arm_hold(self) -> None:
        if self._hold_task is not None and not self._hold_task.done():
            return
        self._hold_task = asyncio.create_task(self._hold_vad())

    async def _hold_vad(self) -> None:
        await asyncio.sleep(VAD_INTERRUPT_SECS)
        if self._vad_started_at is None or not self._bot_speaking:
            return
        into = self._clock() - self._bot_started_at
        speech = self._clock() - self._vad_started_at
        if should_interrupt(
            bot_speaking=True,
            word_count=0,
            min_words=self._min_words,
            vad_speech_secs=speech,
            secs_into_bot_speech=into,
            stt_confidence=None,
            from_vad=True,
        ):
            await self.report_user_turn_started()

    def _cancel_hold(self) -> None:
        if self._hold_task is not None and not self._hold_task.done():
            self._hold_task.cancel()
        self._hold_task = None


class SpokenTextTracker(FrameProcessor):
    """Remember sentence audio and, on interrupt, keep only the played words."""

    def __init__(
        self,
        context: LLMContext,
        *,
        word_timestamps: bool,
        call_id: str,
        clock: Callable[[], float] | None = None,
        on_user_activity: Callable[[], None] | None = None,
        on_bot_audio: Callable[[], None] | None = None,
        on_bot_stopped: Callable[[], None] | None = None,
        on_user_speaking: Callable[[], None] | None = None,
        on_user_turn_ended: Callable[[], None] | None = None,
        on_interrupted: Callable[[str, str], None] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(enable_direct_mode=True, **kwargs)
        self._context = context
        self._word_timestamps = word_timestamps
        self._call_id = call_id
        self._clock = clock or time.monotonic
        self.on_user_activity = on_user_activity
        self.on_bot_audio = on_bot_audio
        self.on_bot_stopped = on_bot_stopped
        self.on_user_speaking = on_user_speaking
        self.on_user_turn_ended = on_user_turn_ended
        self.on_interrupted = on_interrupted
        self.events: list[dict[str, str]] = []
        self._sentences: list[SentenceAudio] = []
        self._pending_audio = 0.0
        self._words: list[str] = []
        self._playback_started: float | None = None

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, TTSStartedFrame):
            self._sentences = []
            self._pending_audio = 0.0
            self._words = []
        elif isinstance(frame, TTSAudioRawFrame):
            if frame.sample_rate > 0:
                self._pending_audio += frame.num_frames / frame.sample_rate
            if self.on_bot_audio is not None:
                self.on_bot_audio()
        elif isinstance(frame, TTSTextFrame):
            if self._word_timestamps:
                self._words.append(frame.text)
            else:
                self._sentences.append(SentenceAudio(frame.text, self._pending_audio))
                self._pending_audio = 0.0
        elif isinstance(frame, BotStartedSpeakingFrame):
            if self._playback_started is None:
                self._playback_started = self._clock()
            if self.on_bot_audio is not None:
                self.on_bot_audio()
        elif isinstance(frame, BotStoppedSpeakingFrame):
            self._playback_started = None
            if self.on_bot_stopped is not None:
                self.on_bot_stopped()
        elif isinstance(frame, VADUserStartedSpeakingFrame):
            if self.on_user_speaking is not None:
                self.on_user_speaking()
        elif isinstance(frame, UserStoppedSpeakingFrame):
            if self.on_user_turn_ended is not None:
                self.on_user_turn_ended()
        elif isinstance(frame, TranscriptionFrame | InterimTranscriptionFrame):
            if self.on_user_activity is not None:
                self.on_user_activity()
        elif isinstance(frame, InterruptionFrame):
            self._emit_interruption()
        await self.push_frame(frame, direction)

    def _emit_interruption(self) -> None:
        played = 0.0
        if self._playback_started is not None:
            played = max(0.0, self._clock() - self._playback_started)
        if self._word_timestamps:
            spoken = _join_words(self._words)
            unspoken = ""
        else:
            spoken, unspoken = truncate_spoken(self._sentences, played)
        rewrite_assistant_message(self._context, spoken)
        event = {"spoken_text": spoken, "unspoken_text": unspoken}
        self.events.append(event)
        if self.on_interrupted is not None:
            self.on_interrupted(spoken, unspoken)
        structlog.get_logger("cardagent.pipeline").info(
            "turn.interrupted",
            call_id=self._call_id,
            spoken_text=spoken,
            unspoken_text=unspoken,
        )
        self._playback_started = None


def _join_words(words: list[str]) -> str:
    text = ""
    for word in words:
        if not word:
            continue
        if not text or word.startswith(" ") or text.endswith(" "):
            text += word
        else:
            text += " " + word
    return text.strip()
