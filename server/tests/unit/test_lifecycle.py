"""Idle prompt, idle hangup, and max-call wrap-up on a fake clock."""

from __future__ import annotations

from cardagent.pipeline.lifecycle import CallLifecycle, LifecycleAction, ManualClock


def _life(
    *,
    idle: float = 30,
    limit: float = 600,
) -> tuple[CallLifecycle, ManualClock]:
    clock = ManualClock()
    return CallLifecycle(idle_timeout_secs=idle, max_call_seconds=limit, clock=clock), clock


def test_silence_prompts_once_then_ends() -> None:
    life, _clock = _life()
    assert life.advance(15) is LifecycleAction.prompt
    assert life.advance(14) is None
    assert life.advance(1) is LifecycleAction.end_idle
    assert life.end_reason == "idle"


def test_user_speech_resets_the_prompt() -> None:
    life, _clock = _life()
    assert life.advance(15) is LifecycleAction.prompt
    life.note_user_activity()
    assert life.advance(15) is LifecycleAction.prompt


def test_bot_audio_does_not_count_as_silence() -> None:
    life, _clock = _life()
    assert life.advance(15) is LifecycleAction.prompt
    life.note_bot_audio()
    assert life.advance(20) is None
    life.note_bot_stopped()
    assert life.advance(14) is None
    assert life.advance(1) is LifecycleAction.end_idle


def test_max_length_wraps_up_then_ends_while_the_caller_is_active() -> None:
    life, clock = _life()
    clock.advance(570)
    life.note_user_activity()
    assert life.tick() is LifecycleAction.wrap_up
    clock.advance(30)
    life.note_user_activity()
    assert life.tick() is LifecycleAction.end_max
    assert life.end_reason == "timeout"


def test_a_long_question_is_not_silence() -> None:
    life, _clock = _life()
    life.note_user_speaking()
    assert life.advance(40) is None
    life.note_user_turn_ended()
    assert life.advance(10) is None


def test_waiting_for_the_answer_is_not_silence_until_the_grace_runs_out() -> None:
    life, _clock = _life()
    life.note_user_turn_ended()
    assert life.advance(24) is None
    # The reply never came: silence counts again from the end of the grace period.
    assert life.advance(14) is None
    assert life.advance(1) is LifecycleAction.prompt


def test_the_reply_starting_ends_the_wait() -> None:
    life, _clock = _life()
    life.note_user_turn_ended()
    assert life.advance(10) is None
    life.note_bot_audio()
    life.note_bot_stopped()
    assert life.advance(14) is None
    assert life.advance(1) is LifecycleAction.prompt


def test_hangup_waits_three_seconds_after_the_goodbye_finishes() -> None:
    life, _clock = _life()
    life.note_bot_audio()
    life.request_hangup()  # the tool ran while the goodbye was playing
    assert life.advance(5) is None  # still talking
    life.note_bot_stopped()
    assert life.advance(2.9) is None
    assert life.advance(0.2) is LifecycleAction.hang_up
    assert life.end_reason == "agent_end"


def test_hangup_waits_for_a_goodbye_spoken_after_the_tool() -> None:
    life, _clock = _life()
    life.request_hangup()  # the tool ran first, the goodbye comes next
    assert life.advance(2) is None
    life.note_bot_audio()
    assert life.advance(4) is None
    life.note_bot_stopped()
    assert life.advance(3.1) is LifecycleAction.hang_up


def test_hangup_after_a_goodbye_that_already_played() -> None:
    life, clock = _life()
    life.note_bot_audio()
    life.note_bot_stopped()
    clock.advance(1)
    life.request_hangup()
    assert life.advance(2.9) is None
    assert life.advance(0.2) is LifecycleAction.hang_up


def test_the_caller_speaking_cancels_the_hangup() -> None:
    life, _clock = _life()
    life.note_bot_audio()
    life.request_hangup()
    life.note_bot_stopped()
    life.advance(2)
    life.note_user_speaking()
    life.note_user_turn_ended()
    assert life.advance(10) is None


def test_hangup_happens_even_if_no_goodbye_is_ever_spoken() -> None:
    life, _clock = _life()
    life.request_hangup()
    assert life.advance(7.9) is None
    assert life.advance(0.2) is LifecycleAction.hang_up
