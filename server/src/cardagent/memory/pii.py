"""Mask phone numbers, emails, and the PII shapes stored transcripts must not keep.

This is the storage redactor used when ``consent_data_storage`` is false. The
C12 guardrail redactor is a separate component.
"""

from __future__ import annotations

import re
from typing import Any

_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
_AADHAAR = re.compile(r"(?<![\d+])\d{4}\s?\d{4}\s?\d{4}(?!\d)")
_E164 = re.compile(r"\+[1-9]\d{6,14}")
_INDIA_MOBILE = re.compile(r"(?<!\d)[6-9]\d{9}(?!\d)")
_CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")


def _last4(raw: str) -> str:
    digits = re.sub(r"\D", "", raw)
    return f"******{digits[-4:]}"


def _luhn(digits: str) -> bool:
    total = 0
    for index, char in enumerate(reversed(digits)):
        value = int(char)
        if index % 2 == 1:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return total % 10 == 0


def _mask_card(match: re.Match[str]) -> str:
    digits = re.sub(r"\D", "", match.group(0))
    if 13 <= len(digits) <= 19 and _luhn(digits):
        return "[redacted-card]"
    return match.group(0)


def redact_pii(text: str) -> str:
    """Mask contact details and government or card numbers. Last 4 phone digits stay."""
    masked = _EMAIL.sub("[redacted-email]", text)
    masked = _PAN.sub("[redacted-pan]", masked)
    masked = _E164.sub(lambda match: _last4(match.group(0)), masked)
    masked = _INDIA_MOBILE.sub(lambda match: _last4(match.group(0)), masked)
    masked = _AADHAAR.sub("[redacted-aadhaar]", masked)
    return _CARD.sub(_mask_card, masked)


def redact_payload(value: Any) -> Any:
    """Redact strings inside an event payload. Identifiers and numbers stay."""
    if isinstance(value, str):
        return redact_pii(value)
    if isinstance(value, dict):
        return {str(key): redact_payload(item) for key, item in value.items()}
    if isinstance(value, list):
        return [redact_payload(item) for item in value]
    return value
