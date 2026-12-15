"""Decide how a finished call ended when the call itself did not say.

The live call records a goal outcome (a lead, a callback). It cannot tell
"the caller said no" or "the caller left" on its own, so those are decided
here once the call is over. The analytics page uses the same rule for older
calls that were stored without an outcome.
"""

from __future__ import annotations

import re

_STOP = re.compile(
    r"not interested|no thanks|no thank you|don'?t call|do not call|stop calling"
    r"|\bstop\b|interested nahi|nahi chahiye|nahin chahiye|mat karo|mujhe nahi|"
    r"रुचि नहीं|नहीं चाहिए|इंटरेस्टेड नहीं",
    re.IGNORECASE,
)


def final_outcome(
    stored: str | None,
    end_reason: str | None,
    last_caller_line: str = "",
) -> str:
    """One of the outcome names.

    * a stored goal outcome (lead, callback) stands;
    * a caller who said no or stop as the last line is ``not_interested``;
    * a call Dhwani ended on purpose, or that passed the caller to a person
      (stored ``info_only``), is ``info_only``;
    * anything else, such as the caller leaving or the line going quiet, is
      ``dropped``.
    """
    if stored in ("lead_captured", "callback_scheduled"):
        return stored
    if stored == "not_interested" or _STOP.search(last_caller_line):
        return "not_interested"
    if stored == "info_only" or end_reason == "agent_end":
        return "info_only"
    return "dropped"
