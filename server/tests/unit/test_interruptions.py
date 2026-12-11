"""Barge-in rules and sentence truncation. No provider calls."""

from __future__ import annotations

from pipecat.services.sarvam.tts import SarvamTTSService
from pipecat.services.tts_service import InterruptibleTTSService
from pipecat.utils.text.word_count import count_spoken_words

from cardagent.pipeline.interruptions import (
    SentenceAudio,
    should_interrupt,
    truncate_spoken,
    tts_emits_word_timestamps,
)


def test_backchannel_does_not_interrupt() -> None:
    for word in ("uh-huh", "okay"):
        assert count_spoken_words(word) < 2
        assert not should_interrupt(
            bot_speaking=True,
            word_count=count_spoken_words(word),
            min_words=2,
            vad_speech_secs=0.2,
            secs_into_bot_speech=1.0,
            stt_confidence=0.9,
            from_vad=False,
        )


def test_two_words_or_long_vad_interrupt() -> None:
    assert should_interrupt(
        bot_speaking=True,
        word_count=2,
        min_words=2,
        vad_speech_secs=0.1,
        secs_into_bot_speech=1.0,
        stt_confidence=0.5,
        from_vad=False,
    )
    assert should_interrupt(
        bot_speaking=True,
        word_count=0,
        min_words=2,
        vad_speech_secs=0.61,
        secs_into_bot_speech=1.0,
        stt_confidence=None,
        from_vad=True,
    )
    assert not should_interrupt(
        bot_speaking=True,
        word_count=0,
        min_words=2,
        vad_speech_secs=0.6,
        secs_into_bot_speech=1.0,
        stt_confidence=None,
        from_vad=True,
    )


def test_echo_window_ignores_vad_unless_confidence_is_high() -> None:
    assert not should_interrupt(
        bot_speaking=True,
        word_count=0,
        min_words=2,
        vad_speech_secs=0.7,
        secs_into_bot_speech=0.1,
        stt_confidence=0.2,
        from_vad=True,
    )
    assert should_interrupt(
        bot_speaking=True,
        word_count=2,
        min_words=2,
        vad_speech_secs=0.0,
        secs_into_bot_speech=0.1,
        stt_confidence=0.8,
        from_vad=False,
    )


def test_sentence_truncation_keeps_a_played_prefix() -> None:
    sentences = [
        SentenceAudio("Hello there friend.", 1.0),
        SentenceAudio("The annual fee is four hundred.", 1.0),
    ]
    spoken, unspoken = truncate_spoken(sentences, 1.5)
    assert spoken == "Hello there friend. The annual fee"
    assert unspoken == "is four hundred."
    all_spoken, none_left = truncate_spoken(sentences, 2.0)
    assert "four hundred." in all_spoken
    assert none_left == ""
    nothing, rest = truncate_spoken(sentences, 0.0)
    assert nothing == ""
    assert "Hello there friend." in rest


def test_sarvam_tts_has_no_word_timestamps() -> None:
    assert issubclass(SarvamTTSService, InterruptibleTTSService)
    assert tts_emits_word_timestamps(type("NoWords", (), {"_push_text_frames": True})()) is False
    assert tts_emits_word_timestamps(type("Words", (), {"_push_text_frames": False})()) is True
