"""A wrong fee or a promise is replaced before it can be spoken."""

from __future__ import annotations

from pipecat.frames.frames import (
    BotStoppedSpeakingFrame,
    Frame,
    LLMFullResponseEndFrame,
    LLMTextFrame,
    TTSSpeakFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.processors.frame_processor import FrameDirection

from cardagent.guardrails.output import SentenceGuard
from cardagent.guardrails.speak import FACT_LINES, spoken_sentence, take_sentences
from cardagent.telemetry.observer import TimingObserver
from cardagent.telemetry.sink import EventSink

_MS = 1_000_000


def test_a_decimal_stays_inside_the_sentence() -> None:
    ready, rest = take_sentences("Interest is 3.75% a month. Next starts")
    assert ready == ["Interest is 3.75% a month."]
    assert rest == "Next starts"


def test_a_wrong_fee_becomes_a_safe_line() -> None:
    spoken, flags = spoken_sentence(
        "The Millennia annual fee is ₹99999.",
        card_id="hdfc-millennia",
    )
    assert flags
    assert "99999" not in spoken
    assert "double-check" in spoken.casefold()


def test_a_published_fee_is_left_alone() -> None:
    spoken, flags = spoken_sentence(
        "The Millennia annual fee is ₹1000.",
        card_id="hdfc-millennia",
    )
    assert flags == []
    assert spoken == "The Millennia annual fee is ₹1000."


def test_a_guarantee_uses_the_published_wording() -> None:
    spoken, flags = spoken_sentence(
        "This card has guaranteed approval.",
        card_id="hdfc-millennia",
    )
    assert flags
    assert "guaranteed" not in spoken.casefold()
    assert "eligible" in spoken.casefold()


class _Capture(SentenceGuard):
    def __init__(self, card_id: str) -> None:
        super().__init__(card_id=lambda: card_id)
        self.spoken: list[str] = []

    async def push_frame(
        self,
        frame: Frame,
        direction: FrameDirection = FrameDirection.DOWNSTREAM,
    ) -> None:
        if isinstance(frame, LLMTextFrame):
            self.spoken.append(frame.text)


async def test_the_voice_hears_the_safe_line_not_the_wrong_fee() -> None:
    guard = _Capture("hdfc-millennia")
    await guard.process_frame(
        LLMTextFrame(text="The Millennia annual fee is "),
        FrameDirection.DOWNSTREAM,
    )
    assert guard.spoken == []
    await guard.process_frame(LLMTextFrame(text="₹99999. "), FrameDirection.DOWNSTREAM)
    assert len(guard.spoken) == 1
    assert "99999" not in guard.spoken[0]
    assert "double-check" in guard.spoken[0].casefold()


async def test_the_greeting_is_not_rewritten() -> None:
    guard = _Capture("hdfc-millennia")
    greeting = TTSSpeakFrame(text="This call can be recorded.")
    await guard.process_frame(greeting, FrameDirection.DOWNSTREAM)
    assert guard.spoken == []


async def test_a_line_without_a_stop_is_checked_when_the_reply_ends() -> None:
    guard = _Capture("hdfc-millennia")
    await guard.process_frame(
        LLMTextFrame(text="Your approval is guaranteed approval"),
        FrameDirection.DOWNSTREAM,
    )
    assert guard.spoken == []
    await guard.process_frame(LLMFullResponseEndFrame(), FrameDirection.DOWNSTREAM)
    assert guard.spoken
    assert "guaranteed" not in guard.spoken[0].casefold()


async def test_check_time_is_stored_on_the_reply() -> None:
    observer = TimingObserver(EventSink())
    await observer.note(UserStoppedSpeakingFrame(), 0)
    observer.note_guard(1.5)
    observer.note_guard(0.5)
    await observer.note(BotStoppedSpeakingFrame(), 10 * _MS)
    assert observer.completed[0].guard_ms == 2


def test_no_rewrite_is_spoken_as_an_instruction() -> None:
    from cardagent.knowledge.compliance import load_compliance

    for item in load_compliance()["prohibited_phrases"]:
        spoken, flags = spoken_sentence(f"Yes, {item['phrase']}.", card_id="hdfc-millennia")
        assert flags
        for part in spoken.split(". "):
            first = part.strip().casefold()
            assert not first.startswith(("say ", "speak ", "do not ", "sirf ", "complaint "))


def test_a_warning_may_name_the_secret() -> None:
    spoken, flags = spoken_sentence("HDFC will never ask for your OTP.", card_id=None)
    assert flags == []
    assert spoken == "HDFC will never ask for your OTP."


def test_asking_for_the_secret_is_still_blocked() -> None:
    for line in ("Please tell me your OTP.", "My PAN is ABCDE1234F, never share it."):
        _, flags = spoken_sentence(line, card_id=None)
        assert flags


def test_flight_is_fine_on_a_travel_card_but_not_alone() -> None:
    ok, flags = spoken_sentence("Lounge access is free before your flight.", card_id=None)
    assert flags == [] and "flight" in ok
    _, flags = spoken_sentence("Book me a flight to Goa.", card_id=None)
    assert flags


def test_a_fee_spoken_in_words_is_checked() -> None:
    _, flags = spoken_sentence("The annual fee is five hundred rupees.", card_id="hdfc-millennia")
    assert [f.kind.value for f in flags] == ["fact_mismatch"]
    _, flags = spoken_sentence("The annual fee is one thousand rupees.", card_id="hdfc-millennia")
    assert flags == []
    _, flags = spoken_sentence("Annual fee paanch sau rupaye hai.", card_id="hdfc-millennia")
    assert [f.kind.value for f in flags] == ["fact_mismatch"]
    _, flags = spoken_sentence("One of the best things is rewards.", card_id="hdfc-millennia")
    assert flags == []


async def _feed(guard: _Capture, *pieces: str) -> None:
    for piece in pieces:
        await guard.process_frame(LLMTextFrame(text=piece), FrameDirection.DOWNSTREAM)
    await guard.process_frame(LLMFullResponseEndFrame(), FrameDirection.DOWNSTREAM)


async def test_the_first_six_words_are_spoken_before_the_sentence_ends() -> None:
    guard = _Capture("hdfc-millennia")
    await guard.process_frame(
        LLMTextFrame(text="Sure, I can help you with that "), FrameDirection.DOWNSTREAM
    )
    assert "".join(guard.spoken).strip() == "Sure, I can help you with"
    await guard.process_frame(LLMTextFrame(text="today. Next one"), FrameDirection.DOWNSTREAM)
    # Only what is left of the sentence is spoken, not the first words twice.
    assert "".join(guard.spoken).strip() == "Sure, I can help you with that today."


async def test_a_short_first_sentence_waits_for_its_end() -> None:
    guard = _Capture("hdfc-millennia")
    await guard.process_frame(LLMTextFrame(text="Yes, of course "), FrameDirection.DOWNSTREAM)
    assert guard.spoken == []


async def test_a_wrong_fee_after_the_early_words_is_still_replaced() -> None:
    guard = _Capture("hdfc-millennia")
    await _feed(guard, "The Millennia card has an annual fee of ", "₹99999 for everyone. ")
    said = "".join(guard.spoken)
    assert "99999" not in said
    assert "double-check that" in said


async def test_only_the_first_sentence_is_split() -> None:
    guard = _Capture("hdfc-millennia")
    await _feed(guard, "Okay. Here is the second sentence with many words in it. ")
    assert [s.strip() for s in guard.spoken] == [
        "Okay.",
        "Here is the second sentence with many words in it.",
    ]


async def test_an_unsafe_start_waits_for_the_whole_sentence() -> None:
    guard = _Capture("hdfc-millennia")
    await guard.process_frame(
        LLMTextFrame(text="This card has guaranteed approval for sure "),
        FrameDirection.DOWNSTREAM,
    )
    assert guard.spoken == []


async def test_the_safe_line_changes_wording_between_replies() -> None:
    guard = _Capture("hdfc-millennia")
    await _feed(guard, "The annual fee is ₹99999. ")
    first = "".join(guard.spoken).strip()
    guard.spoken.clear()
    await _feed(guard, "The annual fee is ₹99999. ")
    second = "".join(guard.spoken).strip()
    assert first and second and first != second


async def test_the_same_safe_line_is_spoken_once_per_reply() -> None:
    guard = _Capture("hdfc-millennia")
    await _feed(
        guard,
        "The annual fee is ₹99999. The joining fee is ₹88888. The forex markup is 77 percent. ",
    )
    said = "".join(guard.spoken)
    assert sum(said.count(line) for line in FACT_LINES) == 1
