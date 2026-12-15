"""Turn one checked sentence into the line that may be spoken."""

from __future__ import annotations

import re

from cardagent.contracts.guardrail_flag_schema import GuardrailFlag, Kind
from cardagent.guardrails.checker import check_utterance
from cardagent.knowledge.compliance import load_compliance

# Generic on purpose. The guard rotates through these so the same words are not
# heard twice in a row on one call.
FACT_LINES = (
    "Let me double-check that for you.",
    "I want to be sure about that one.",
    "Let me verify that before I answer.",
)
_FACT = FACT_LINES[0]
_PROMISE = "I can only say what is published for this card."
_SECRET = "Please don't share that. This call doesn't need it."
_STEER = "I can help with HDFC credit cards. What would you like to know?"
# A rewrite line can be a note to the model ("Say the fee...") instead of words
# for the caller. A rewrite with any such sentence is never spoken.
_INSTRUCTION = re.compile(
    r"^(?:say|speak|do not|don't|sirf|complaint|bolo|boliye|mat)\b",
    re.IGNORECASE,
)


def spoken_sentence(sentence: str, *, card_id: str | None) -> tuple[str, list[GuardrailFlag]]:
    """The line to speak, and the flags that changed it.

    A clean sentence is returned unchanged. A flagged sentence is replaced
    with one short line. The replacement is not checked again.
    """
    flags = check_utterance(sentence, card_id=card_id, from_agent=True)
    if not flags:
        return sentence.strip(), []
    return _replacement(sentence, flags), flags


def _replacement(sentence: str, flags: list[GuardrailFlag]) -> str:
    kinds = {flag.kind for flag in flags}
    if Kind.pii in kinds:
        return _SECRET
    if Kind.injection in kinds:
        return _STEER
    if Kind.prohibited_claim in kinds:
        rewrite = _caller_rewrite(sentence)
        return rewrite if rewrite is not None else _PROMISE
    if Kind.fact_mismatch in kinds:
        return _FACT
    if Kind.off_topic in kinds:
        return _STEER
    return _STEER


def _caller_rewrite(sentence: str) -> str | None:
    raw = load_compliance().get("prohibited_phrases")
    if not isinstance(raw, list):
        return None
    folded = sentence.casefold()
    for item in raw:
        if not isinstance(item, dict):
            continue
        entry = item
        phrase = entry.get("phrase")
        rewrite = entry.get("rewrite")
        if not isinstance(phrase, str) or not isinstance(rewrite, str):
            continue
        text = rewrite.strip()
        if phrase.casefold() in folded and text and not _is_instruction(text):
            return text
    return None


def _is_instruction(text: str) -> bool:
    return any(_INSTRUCTION.match(part.strip()) for part in re.split(r"(?<=[.!?।])\s+", text))


def take_sentences(buffer: str) -> tuple[list[str], str]:
    """Split finished sentences off ``buffer``. A decimal point stays put.

    A sentence ends at ``.``, ``?``, ``!``, or ``।`` when that mark is
    followed by a space or the end of the buffer. ``3.75`` is not a split.
    """
    ready: list[str] = []
    rest = buffer
    while rest:
        match = re.search(r"[.!?।](?=\s|$)", rest)
        if match is None:
            break
        end = match.end()
        sentence = rest[:end].strip()
        rest = rest[end:].lstrip()
        if sentence:
            ready.append(sentence)
    return ready, rest
