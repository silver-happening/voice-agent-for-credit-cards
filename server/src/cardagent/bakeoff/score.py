"""Word error rate and number accuracy for the provider bake-off.

These functions never call a network. A round trip through text-to-speech is
not human speech, so callers must label that kind of score.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

HINGLISH_WER_MAX = 0.15
NUMBER_RECALL_MIN = 0.95

_NON_WORD = re.compile(r"[^\w\s.]+", re.UNICODE)
_DECIMAL = re.compile(r"\d+(?:\.\d+)?")
_THOUSANDS = re.compile(r"(?<=\d),(?=\d)")
_STRAY_DOT = re.compile(r"(?<!\d)\.(?!\d)")


def normalize(text: str) -> str:
    """Lowercase, drop punctuation, and join thousands separators."""
    cleaned = text.lower().replace("₹", " ")
    cleaned = _THOUSANDS.sub("", cleaned)
    cleaned = _STRAY_DOT.sub(" ", cleaned)
    cleaned = _NON_WORD.sub(" ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def tokenize(text: str) -> list[str]:
    return [token for token in normalize(text).split(" ") if token]


def edit_distance(reference: Sequence[str], hypothesis: Sequence[str]) -> int:
    """Levenshtein distance over tokens."""
    previous = list(range(len(hypothesis) + 1))
    for index, ref_token in enumerate(reference, start=1):
        current = [index]
        for hyp_index, hyp_token in enumerate(hypothesis, start=1):
            cost = 0 if ref_token == hyp_token else 1
            current.append(
                min(
                    current[hyp_index - 1] + 1,
                    previous[hyp_index] + 1,
                    previous[hyp_index - 1] + cost,
                )
            )
        previous = current
    return previous[-1]


def wer(reference: str, hypothesis: str) -> tuple[int, int]:
    """Return ``(edits, reference_tokens)`` for one line."""
    ref_tokens = tokenize(reference)
    hyp_tokens = tokenize(hypothesis)
    if not ref_tokens:
        return (0, 0)
    return (edit_distance(ref_tokens, hyp_tokens), len(ref_tokens))


def extract_numbers(text: str) -> list[str]:
    flat = text.replace(",", "").replace("₹", "")
    return _DECIMAL.findall(flat)


def number_hits(expected: Sequence[str], hypothesis: str) -> tuple[int, int]:
    """Return ``(matched, expected)`` for the numbers that should appear."""
    found = set(extract_numbers(hypothesis))
    hits = sum(1 for number in expected if number in found)
    return (hits, len(expected))


def corpus_wer(pairs: Sequence[tuple[str, str]]) -> float | None:
    """Micro word error rate: total edits divided by total reference tokens."""
    edits = 0
    tokens = 0
    for reference, hypothesis in pairs:
        line_edits, line_tokens = wer(reference, hypothesis)
        edits += line_edits
        tokens += line_tokens
    if tokens == 0:
        return None
    return edits / tokens


def corpus_number_recall(rows: Sequence[tuple[Sequence[str], str]]) -> float | None:
    hits = 0
    expected = 0
    for numbers, hypothesis in rows:
        line_hits, line_expected = number_hits(numbers, hypothesis)
        hits += line_hits
        expected += line_expected
    if expected == 0:
        return None
    return hits / expected


def meets_stt_gate(hinglish_wer: float | None, number_recall: float | None) -> bool:
    """True only when both measured gates are present and inside the bar."""
    if hinglish_wer is None or number_recall is None:
        return False
    return hinglish_wer <= HINGLISH_WER_MAX and number_recall >= NUMBER_RECALL_MIN


def median(values: Sequence[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2
