"""Indian mobile numbers, stored as E.164.

A caller is remembered by this number. The browser visitor id stays on the
call, and it is not the lookup key.
"""

from __future__ import annotations

import re

_NATIONAL = re.compile(r"^[6-9]\d{9}$")


def indian_mobile_e164(raw: str) -> str | None:
    """Return ``+91`` plus 10 digits, or ``None`` when the number is not a mobile."""
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]
    if _NATIONAL.fullmatch(digits) is None:
        return None
    return f"+91{digits}"
