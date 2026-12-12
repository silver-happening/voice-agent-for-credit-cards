"""Spoken callback times land inside 9am-8pm India time."""

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest

from cardagent.tools.when import CallbackTimeError, parse_callback_time

NOW = datetime(2026, 12, 12, 4, 30, tzinfo=UTC)  # 10:00 IST
IST = ZoneInfo("Asia/Kolkata")


def test_english_and_hinglish_afternoon() -> None:
    english = parse_callback_time("tomorrow at 5 pm", now=NOW)
    hinglish = parse_callback_time("kal shaam 5 baje", now=NOW)
    morning = parse_callback_time("parso subah 9 baje", now=NOW)
    assert english == hinglish
    assert english.astimezone(IST).strftime("%Y-%m-%d %H:%M") == "2026-12-13 17:00"
    assert morning.astimezone(IST).strftime("%Y-%m-%d %H:%M") == "2026-12-14 09:00"


def test_eight_pm_is_allowed_and_later_is_not() -> None:
    allowed = parse_callback_time("today at 8 pm", now=NOW)
    assert allowed.astimezone(IST).hour == 20
    with pytest.raises(CallbackTimeError) as late:
        parse_callback_time("today at 11 pm", now=NOW)
    assert late.value.code == "outside_hours"


def test_past_time_is_refused() -> None:
    with pytest.raises(CallbackTimeError) as past:
        parse_callback_time("yesterday at 5 pm", now=NOW)
    assert past.value.code == "time_in_past"
