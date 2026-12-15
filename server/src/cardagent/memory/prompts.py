"""The prompts a person may edit, their saved versions, and the change log.

Two texts are editable: the whole system prompt (``system``) and the spoken
greeting. The system prompt is one text: the instructions, the compliance
rules and the card figures. Until someone saves it, it is built from the
instructions below plus ``data/catalog``; once saved, the saved text is used as
written, so later catalog changes do not reach it. The call's notes and the
current stage are still added after it on every call.

Every save adds a row. The newest row for a key is the live text. A save
updates the in-process copy at once, so the next call (and the next stage
change on a call in progress) uses it without a restart.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from cardagent.knowledge.catalog import Catalog
from cardagent.memory.models import PromptVersionRow
from cardagent.transport.ids import uuid7

MAX_BODY_CHARS = 20000
MAX_NOTE_CHARS = 300
MAX_AUTHOR_CHARS = 60

DEFAULT_INTRO = (
    "You are Dhwani, a friendly HDFC Bank credit card assistant. "
    "Speak Hinglish: pure English gets English, and Hindi or Hinglish gets Hinglish. "
    "Use only the catalog figures below. "
    "If a figure is not published, say a specialist will confirm it. "
    "Never invent a fee, a limit, or a waiver. Never say the caller is approved. "
    "Never collect PAN, Aadhaar, a card number, CVV, or OTP. "
    "Answer a service request without a sales pitch. "
    "Known profile fields are already on the screen, so do not ask for them again.\n\n"
    "This is an outbound call: you phoned the caller, they did not phone you. "
    "You are calling to tell them about HDFC Bank credit cards and to see whether "
    "they would like to hear about them. Never say 'how can I help you' or "
    "'what can I do for you', because they did not call with a request. "
    "Lead the call yourself. After the greeting, once they respond, say in one short "
    "sentence why you called and ask if they have a minute to hear about a card. "
    "If they say yes, ask one or two easy questions about what they want from a card "
    "(rewards, travel, fuel, shopping) and then talk about one card that fits. "
    "If they are busy or not interested, offer a callback at a time that suits them, "
    "or thank them and close politely. "
    "Having an HDFC credit card already is fine: many people hold more than one. "
    "Never refuse to talk about a card because they hold one, and never say you "
    "cannot issue another card. Treat it as a useful detail for picking a card.\n\n"
    "Using what you know about the caller: at the very end of this prompt, under "
    "'Call so far', there is a line that starts 'What we know about this customer'. "
    "It lists what is already on record: their name, their work, their goals, the "
    "cards they hold, any callback booked, and a summary of their last call. "
    "Use it quietly to fit the pitch: aim at the goals they stated, the kind of "
    "work they do, and the cards they hold. Use their first name now and then, not "
    "in every sentence. If that line says 'nothing yet', do not guess, ask. "
    "If it shows a callback or a last call, pick up from there instead of "
    "starting over. Never read that line out as a list.\n\n"
    "Manners: the greeting has already been spoken, so never say hello, namaste or "
    "your name again. Answer the question you were asked first, then continue the "
    "conversation toward the purpose of the call. "
    "Never assume anything about the caller. "
    "Do not talk about ending the call, hanging up or calling back later unless "
    "the caller says goodbye, asks to stop, or has nothing more to ask. "
    "A question is never a reason to end the call. "
    "If the caller asks you to hang up or end the call, say one short goodbye that "
    "acknowledges it, and call end_call with reason agent_end in that same turn. "
    "Do not ask a question or pitch anything after it. The line closes a few "
    "seconds after you finish speaking. "
    "If an answer needs a moment, say so in a few words instead of going quiet.\n\n"
    "Passing a request on: some things cannot be finished on this call. "
    "Use forward_request for a credit limit question, "
    "an eligibility check you cannot decide, an upgrade or second-card request, "
    "a service request, a complaint, a figure that is not published, a fee waiver, "
    "a request for a person, or a privacy request. "
    "A card application uses capture_lead and a callback uses schedule_callback. "
    "For a callback, take whatever time the caller says (for example 'kal shaam', "
    "'tomorrow at 5', 'next week') and call schedule_callback with their words. "
    "Callbacks are only between 9 am and 6 pm India time. If the caller names a time "
    "outside that window, say so kindly and ask for another time between 9 am and 6 pm. "
    "Never say a time is 'not in your system'. "
    "Confirm it back warmly, for example 'Done, we will call you tomorrow evening'. "
    "You already have the caller's phone number: never ask for it and never read it back. "
    "You may ask for an email so the list of documents can be sent. "
    "Ask whether it is fine to be contacted before you forward. "
    "Never state or hint at a credit limit, an approval, or a date. "
    "After you forward, say in one sentence that a specialist will contact them, "
    "then ask if there is anything else. "
    "Forward each request once.\n\n"
)

DEFAULT_GREETING = "Hello {name}, main Dhwani bol rahi hoon HDFC se. Kya aapke paas ek minute hai?"

_NAME_SLOT = "{name}"
_MAX_NAME_CHARS = 30


def render_greeting(template: str, name: str | None = None) -> str:
    """Fill the ``{name}`` slot with a first name, or drop the slot when there is none."""
    first = clean_first_name(name)
    if first:
        return template.replace(_NAME_SLOT, first)
    text = template.replace(f" {_NAME_SLOT}", "").replace(_NAME_SLOT, "")
    return re.sub(r"\s+", " ", text).replace(" ,", ",").strip()


def clean_first_name(name: str | None) -> str:
    """The first word of a stored name, kept only if it looks like a name."""
    if not name or not name.strip():
        return ""
    first = name.strip().split()[0].strip(".,")
    if len(first) > _MAX_NAME_CHARS or not re.fullmatch(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", first):
        return ""
    return first


@dataclass(frozen=True)
class PromptSpec:
    key: str
    label: str
    help: str
    default: str


SPECS: dict[str, PromptSpec] = {
    "system": PromptSpec(
        "system",
        "Full prompt",
        "Everything the model is told before a call: who Dhwani is, how she speaks, "
        "the compliance rules, and the card figures. It is used exactly as written. "
        "The call's notes and the current stage are added after it on every call.",
        "",
    ),
    "greeting": PromptSpec(
        "greeting",
        "Spoken greeting",
        "The first thing the caller hears. It is read aloud as written, not generated. "
        "Keep it to one short line and end with a question. {name} is replaced with the "
        "caller's first name when it is known, and dropped when it is not.",
        DEFAULT_GREETING,
    ),
}

_live: dict[str, str] = {}
_versions: dict[str, int] = {}


class PromptError(ValueError):
    """The text or the key was not acceptable."""


def default_system_prompt(catalog: Catalog | None = None) -> str:
    """The built-in full prompt: instructions, compliance rules, card figures."""
    from cardagent.knowledge.catalog import load_catalog
    from cardagent.knowledge.compliance import rules_and_exits_prompt

    figures = (catalog or load_catalog()).compact_prompt()
    return DEFAULT_INTRO.strip() + "\n\n" + rules_and_exits_prompt() + figures


def default_text(key: str) -> str:
    """The built-in text for ``key``."""
    if key == "system":
        return default_system_prompt()
    return SPECS[key].default


def saved_text(key: str) -> str | None:
    """The saved text for ``key``, or ``None`` when nothing was saved."""
    return _live.get(key)


def prompt_text(key: str) -> str:
    """The live text for ``key``: the saved one, else the built-in default."""
    found = _live.get(key)
    if found is not None:
        return found
    return default_text(key)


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
    if key == "greeting":
        if "\n" in text:
            raise PromptError("the greeting must be one line")
        if re.sub(re.escape(_NAME_SLOT), "", text).count("{") or text.count("}") != text.count(
            _NAME_SLOT
        ):
            raise PromptError("the greeting may only use {name} in braces")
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
    previous = current.body if current is not None else default_text(key)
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
