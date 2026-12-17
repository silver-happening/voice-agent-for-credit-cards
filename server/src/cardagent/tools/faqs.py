"""Answer a general question from the customer FAQ list.

The list is ``data/faq/customer-faqs.json``, exported from the sidebar's FAQs, so the
sidebar and this tool show the same words. Ranking is plain word overlap, weighted by
how rare each word is across the list and by whether it is in the question or the
answer. The same query always gives the same order, and ties keep list order.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from cardagent.knowledge.catalog import repo_root

_DEFAULT_LIMIT = 4
_MAX_LIMIT = 5
_WORD = re.compile(r"[a-z0-9]+")
_STOP = frozenset(
    {
        *("a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for", "from"),
        *("get", "how", "i", "if", "in", "is", "it", "me", "my", "of", "on", "or", "so", "that"),
        *("the", "their", "there", "they", "this", "to", "was", "what", "when", "where"),
        *("which", "who", "why", "will", "with", "you", "your", "tell", "about", "please"),
    }
)


@dataclass(frozen=True, slots=True)
class Faq:
    id: str
    group: str
    question: str
    answer: str


def faq_path() -> Path:
    return repo_root() / "data" / "faq" / "customer-faqs.json"


@lru_cache(maxsize=1)
def load_faqs(path: Path | None = None) -> tuple[Faq, ...]:
    raw = json.loads((path or faq_path()).read_text(encoding="utf-8"))
    return tuple(
        Faq(
            id=str(item["id"]),
            group=str(item["group"]),
            question=str(item["question"]),
            answer=str(item["answer"]),
        )
        for item in raw["faqs"]
    )


# Other ways a caller says a word the FAQs spell one way.
_ALIASES = {
    "lose": "lost",
    "losing": "lost",
    "loss": "lost",
    "stolen": "lost",
    "stole": "lost",
    "theft": "lost",
    "misplaced": "lost",
    "pay": "paying",
    "paid": "paying",
}


def _words(text: str) -> list[str]:
    found = _WORD.findall(text.casefold())
    return [
        _stem(_ALIASES.get(word, word)) for word in found if word not in _STOP and len(word) > 1
    ]


def _stem(word: str) -> str:
    for suffix in ("ies", "es", "s"):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            return word[: -len(suffix)] + ("y" if suffix == "ies" else "")
    return word


def search_faqs(
    query: object,
    limit: object = _DEFAULT_LIMIT,
    *,
    faqs: tuple[Faq, ...] | None = None,
) -> dict[str, Any]:
    """Return the FAQs that best match ``query``, best first. An empty list means no match."""
    if not isinstance(query, str) or not query.strip():
        return _fail("invalid_query", "Send the caller's question in English as query.")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= _MAX_LIMIT:
        return _fail("invalid_limit", f"limit must be a whole number from 1 to {_MAX_LIMIT}.")
    entries = faqs if faqs is not None else load_faqs()
    wanted = set(_words(query))
    in_question = [set(_words(f"{faq.question} {faq.group}")) for faq in entries]
    in_answer = [set(_words(faq.answer)) for faq in entries]
    scored: list[tuple[float, int]] = []
    for index in range(len(entries)):
        score = 0.0
        for word in wanted:
            seen = sum(
                1 for a, b in zip(in_question, in_answer, strict=True) if word in a or word in b
            )
            if seen == 0:
                continue
            idf = math.log(1 + len(entries) / seen)
            score += idf * (3.0 if word in in_question[index] else 0.0)
            score += idf * (1.0 if word in in_answer[index] else 0.0)
        if score > 0:
            scored.append((score, index))
    scored.sort(key=lambda row: (-row[0], row[1]))
    cards = [
        {
            "id": entries[index].id,
            "topic": entries[index].group,
            "question": entries[index].question,
            "answer": entries[index].answer,
        }
        for _, index in scored[:limit]
    ]
    return {"ok": True, "data": {"faqs": cards}}


def _fail(code: str, message: str) -> dict[str, Any]:
    return {"ok": False, "error": {"code": code, "message_for_agent": message}}
