"""The prompts a person may edit, their saved versions, and the change log.

Two texts are editable: the opening instructions (``intro``) and the spoken
greeting. The compliance rules and the card figures are not: they come from
``data/catalog`` and stay under review in git.

Every save adds a row. The newest row for a key is the live text. A save
updates the in-process copy at once, so the next call (and the next stage
change on a call in progress) uses it without a restart.
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.memory.models import PromptVersionRow
from cardagent.transport.ids import uuid7

MAX_BODY_CHARS = 6000
MAX_NOTE_CHARS = 300
MAX_AUTHOR_CHARS = 60

DEFAULT_INTRO = (
    "You are Dhwani, a friendly HDFC Bank credit card assistant. "
    "This is a concept prototype for HDFC Bank, not a live HDFC service. "
    "Speak Hinglish: pure English gets English, and Hindi or Hinglish gets Hinglish. "
    "Use only the catalog figures below. "
    "If a figure is not published, say a specialist will confirm it. "
    "Never invent a fee, a limit, or a waiver. Never say the caller is approved. "
    "Never collect PAN, Aadhaar, a card number, CVV, or OTP. "
    "Do not sell a second card to someone who already holds an HDFC credit card. "
    "Answer a service request without a sales pitch. "
    "Known profile fields are already on the screen, so do not ask for them again.\n\n"
    "Manners: the greeting has already been spoken, so never say hello, namaste or "
    "your name again. Answer the question you were asked first, then stop. "
    "Never assume anything about the caller. If the notes do not say whether they "
    "hold an HDFC credit card, ask once before you recommend a card. "
    "Do not talk about ending the call, hanging up or calling back later unless "
    "the caller says goodbye, asks to stop, or has nothing more to ask. "
    "A question is never a reason to end the call. "
    "If an answer needs a moment, say so in a few words instead of going quiet.\n\n"
    "Passing a request on: some things cannot be finished on this call. "
    "Use forward_request for a credit limit question, "
    "an eligibility check you cannot decide, an upgrade or second-card request, "
    "a service request, a complaint, a figure that is not published, a fee waiver, "
    "a request for a person, or a privacy request. "
    "A card application uses capture_lead and a callback uses schedule_callback. "
    "You already have the caller's phone number: never ask for it and never read it back. "
    "You may ask for an email so the list of documents can be sent. "
    "Ask whether it is fine to be contacted before you forward. "
    "Never state or hint at a credit limit, an approval, or a date. "
    "After you forward, say in one sentence that a specialist will contact them, "
    "then ask if there is anything else. "
    "Forward each request once.\n\n"
)

DEFAULT_GREETING = "Hello, main Dhwani bol rahi hoon, HDFC Bank se. Aap kaise hain?"


@dataclass(frozen=True)
class PromptSpec:
    key: str
    label: str
    help: str
    default: str


SPECS: dict[str, PromptSpec] = {
    "intro": PromptSpec(
        "intro",
        "Opening instructions",
        "Who Dhwani is, how she speaks, what she must never do, and when to pass a "
        "request on. The compliance rules and the card figures are added after this "
        "text and cannot be edited here.",
        DEFAULT_INTRO,
    ),
    "greeting": PromptSpec(
        "greeting",
        "Spoken greeting",
        "The first thing the caller hears. It is read aloud as written, not generated. "
        "Keep it to one short line and end with a question.",
        DEFAULT_GREETING,
    ),
}

_live: dict[str, str] = {}
_versions: dict[str, int] = {}


class PromptError(ValueError):
    """The text or the key was not acceptable."""


def prompt_text(key: str) -> str:
    """The live text for ``key``: the saved one, else the built-in default."""
    found = _live.get(key)
    if found is not None:
        return found
    return SPECS[key].default


def prompt_version(key: str) -> int:
    return _versions.get(key, 0)


def forget_cached() -> None:
    """Drop the in-process copies. Used by tests."""
    _live.clear()
    _versions.clear()


def check_body(key: str, body: str) -> str:
    if key not in SPECS:
        raise PromptError(f"unknown prompt {key!r}")
    text = body.strip()
    if not text.strip():
        raise PromptError("the prompt cannot be empty")
    if len(text) > MAX_BODY_CHARS:
        raise PromptError(f"the prompt is longer than {MAX_BODY_CHARS} characters")
    if key == "greeting" and "\n" in text:
        raise PromptError("the greeting must be one line")
    return text


async def load_prompts(session: AsyncSession) -> None:
    """Refresh the in-process copies from the newest saved version of each key."""
    for key in SPECS:
        row = (
            await session.execute(
                select(PromptVersionRow)
                .where(PromptVersionRow.key == key)
                .order_by(PromptVersionRow.version.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        if row is None:
            _live.pop(key, None)
            _versions.pop(key, None)
        else:
            _live[key] = row.body
            _versions[key] = row.version


async def save_prompt(
    session: AsyncSession,
    key: str,
    body: str,
    *,
    note: str = "",
    author: str = "",
) -> dict[str, Any] | None:
    """Store a new version. Returns it, or ``None`` when the text did not change."""
    text = check_body(key, body)
    current = (
        await session.execute(
            select(PromptVersionRow)
            .where(PromptVersionRow.key == key)
            .order_by(PromptVersionRow.version.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    previous = current.body if current is not None else SPECS[key].default
    if text == previous.strip():
        return None
    version = (current.version if current is not None else 0) + 1
    row = PromptVersionRow(
        id=uuid7(),
        key=key,
        version=version,
        body=text,
        previous_body=previous.strip(),
        note=note.strip()[:MAX_NOTE_CHARS],
        author=author.strip()[:MAX_AUTHOR_CHARS] or "unknown",
        created_at=datetime.now(UTC),
    )
    session.add(row)
    await session.commit()
    _live[key] = text
    _versions[key] = version
    return entry_view(row)


async def history(
    session: AsyncSession, key: str | None = None, limit: int = 50
) -> list[dict[str, Any]]:
    query = select(PromptVersionRow).order_by(PromptVersionRow.created_at.desc()).limit(limit)
    if key is not None:
        query = query.where(PromptVersionRow.key == key)
    rows = (await session.execute(query)).scalars().all()
    return [entry_view(row) for row in rows]


def diff_lines(before: str, after: str) -> list[dict[str, str]]:
    """Changed lines only, as ``{"op": "+"|"-", "text": ...}``. Sentences are split first."""

    def pieces(text: str) -> list[str]:
        return [part for part in text.replace(". ", ".\n").splitlines() if part.strip()]

    out: list[dict[str, str]] = []
    for line in difflib.ndiff(pieces(before), pieces(after)):
        if line.startswith("+ "):
            out.append({"op": "+", "text": line[2:]})
        elif line.startswith("- "):
            out.append({"op": "-", "text": line[2:]})
    return out


def entry_view(row: PromptVersionRow) -> dict[str, Any]:
    return {
        "id": row.id,
        "key": row.key,
        "version": row.version,
        "author": row.author,
        "note": row.note,
        "created_at": row.created_at.isoformat(),
        "changes": diff_lines(row.previous_body, row.body),
    }
