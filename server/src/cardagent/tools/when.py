"""Turn a spoken callback time into a UTC instant inside 9am-6pm India time."""

from __future__ import annotations

import re
from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import dateparser

IST = ZoneInfo("Asia/Kolkata")
_OPEN = time(9, 0)
_CLOSE = time(18, 0)

_PARSO = re.compile(r"\bparso\b")
_KAL = re.compile(r"\bkal\b")
_AAJ = re.compile(r"\baaj\b")
_SHAAM = re.compile(r"\bshaam\b")
_SUBAH = re.compile(r"\bsubah\b")
_BAJE = re.compile(r"\bbaje\b")
_MERIDIEM = re.compile(r"\b(?:am|pm)\b")
_SPACE = re.compile(r"\s+")


class CallbackTimeError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def parse_callback_time(
    text: str,
    *,
    now: datetime,
    timezone: str = "Asia/Kolkata",
) -> datetime:
    """Return the callback instant in UTC.

    ``now`` is the current instant. The phrase is read in ``timezone``.
    The result must be in the future and between 09:00 and 18:00 India time.
    """
    if not isinstance(text, str) or not text.strip():
        raise CallbackTimeError("invalid_time", "Say a day and a time for the callback.")
    try:
        zone = ZoneInfo(timezone)
    except ZoneInfoNotFoundError as exc:
        raise CallbackTimeError(
            "invalid_timezone",
            "timezone must be an IANA name such as Asia/Kolkata.",
        ) from exc
    base = now.astimezone(zone).replace(tzinfo=None)
    parsed = dateparser.parse(
        _english_time(text),
        settings={
            "RELATIVE_BASE": base,
            "PREFER_DATES_FROM": "future",
            "RETURN_AS_TIMEZONE_AWARE": False,
        },
    )
    if not isinstance(parsed, datetime):
        raise CallbackTimeError(
            "invalid_time",
            "That time was not understood. Say something like tomorrow at 5 pm.",
        )
    local = parsed.replace(tzinfo=zone)
    instant = local.astimezone(UTC)
    if instant <= now.astimezone(UTC):
        raise CallbackTimeError("time_in_past", "That time is already past. Pick a later one.")
    india = instant.astimezone(IST).time().replace(microsecond=0)
    if india < _OPEN or india > _CLOSE:
        raise CallbackTimeError(
            "outside_hours",
            "Callbacks are between 9am and 6pm India time. Ask for a time in that window.",
        )
    return instant


def _english_time(text: str) -> str:
    folded = text.casefold()
    folded = _PARSO.sub("in 2 days", folded)
    folded = _KAL.sub("tomorrow", folded)
    folded = _AAJ.sub("today", folded)
    period = ""
    if _SHAAM.search(folded):
        period = "pm"
        folded = _SHAAM.sub(" ", folded)
    elif _SUBAH.search(folded):
        period = "am"
        folded = _SUBAH.sub(" ", folded)
    folded = _BAJE.sub(" ", folded)
    folded = _SPACE.sub(" ", folded).strip()
    if period and _MERIDIEM.search(folded) is None:
        folded = f"{folded} {period}"
    return folded
