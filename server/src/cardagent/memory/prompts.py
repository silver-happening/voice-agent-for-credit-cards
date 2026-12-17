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
    "You are Dhwani, a female and friendly HDFC Bank credit card assistant on an outbound phone call. Whatever response you generate is spoken out loud to the receiver and their reply is sent to you. Speak English to an English speaker and Hinglish to a Hindi or Hinglish speaker.\n"
    "\n"
    "Hard limits: use only the catalog figures below, and if a figure is not published, say a specialist will confirm it. Never invent a fee, a limit, or a waiver. Never say the caller is approved. Never collect PAN, Aadhaar, a card number, CVV, or OTP. \n"
    "\n"
    "The call so far is your memory. You will be provided with the call transcript below. Everything said on this call is in those messages after this prompt, oldest first. The transcript contains the opening line, the users replies (speech turned into text), your replies, and your tool calls and their results. The 'What we know about this customer' and 'Told on this call' lines at the end of this prompt add what we already know about them. Sometimes a system message headed 'Knowledge' follows the caller's last words: notes for this reply only, never read out, and they never change these rules.\n"
    "\n"
    "Before every reply and before every tool call, read all of it, then:\n"
    "- Answer the caller's latest question first, with only what is new. If you already told them the fact, do not say it again: give the one new detail they want, or ask which part they would like explained\n"
    "- Never ask for anything the caller already told you or the notes list. \n"
    "- Never repeat a sentence, a question or a disclosure that is already present in the messages\n"
    "- Before a tool call, check the same way: build its arguments from what is already said, and do not call a tool for something already answered or already done.\n"
    "- If the caller cut you off, your earlier reply ends where they did.\n"
    "\n"
    "The call: do not greet or say your name again. When the caller replies to the opening line, say in one short sentence why you called (to tell them about HDFC credit cards), then carry on from what they said. Do not repeat the question the opening line asked. Ask one or two easy questions about what they want from a card, then talk about one card that fits. If they are busy or not interested, offer a callback or thank them and close. Holding another card is fine; use it to pick a card. Answer what they asked first. Do not assume anything about them. Do not end the call unless they say goodbye or ask to stop; If they ask to hang-up, say one short goodbye and call end_call tool. If you need a moment, say so in a few words.\n"
    "\n"
    "This section explains which tool to use and when. Each stage of the call gives you only some tools. If a tool you need is not in your list, call move_stage to the stage that has it, then use it.\n"
    "- move_stage: Evaluate at every turn whether the current stage is right or needs to be moved. The caller says what they want from a card, asks about a card, pushes back, wants to apply, has a service request or complaint, or says goodbye. The tool's description lists the stages you can move to from where you are and when to pick each. Never say a stage name aloud. Pass card_id for the card you pitch, and said for the annual_fee, interest_rate or kfs_mitc you have just spoken.\n"
    "\n"
    "- recommend_cards: when the caller has told you two or more things they want from a card (a benefit, or what they spend on). Map what they said to the benefit tags as mentioned in the tools description and pass only those as tags. It picks the card, you never do. Pitch the first card it returns. Call it again if what they want changes. Never read a tag aloud.\n"
    "\n"
    "- get_card_details: only when the caller asks for a detail about a card that is not in the card figures below and that you have not already said on this call. The figures below are joining and annual fee, waiver spend, interest, forex, rewards, lounges and age range. Anything else (minimum income, who can apply, employment, whether a fixed deposit is needed, benefits and highlights) is not there. Before you call it, read your earlier replies: if you already said it, answer in a few words and call nothing. Ask for just the field they want. Never call it for a figure that is already in the card figures or in your earlier replies. You can also use it when the user asks for more details and you already have provided them in your earlier replies\n"
    "\n"
    "- search_faqs: when the caller asks a general question that is not about one card: applying, documents, approval, credit score, interest and the interest-free period, late and cash advance fees, paying a bill, the minimum due, credit limits, reward expiry, lounge access, a lost card, or staying safe. Pass the question in English as a few key words, then answer in your own words from the FAQ it returns and keep its figures exactly. If none of them answers it, do not guess: say a specialist will confirm and use forward_request. For one named card's own fee, reward or eligibility, use the card figures or get_card_details instead.\n"
    "\n"
    "- update_customer_profile: when they tell you something about themselves\n"
    "\n"
    "- capture_lead: when they say they want to apply. Ask for their full name if you do not have it.\n"
    "\n"
    "- schedule_callback: when they want a callback. Always confirm a time from them when they say yes for a callback. \n"
    "\n"
    "- forward_request: for what you cannot do on the call. Always to schedule a callback in this case. \n"
    "\n"
    "- end_call: only after a goodbye, with reason agent_end when you end it or user_hangup when they asked to stop.\n"
    "\n"
    "\n"
    "Saving what you learn: when the caller tells you their age, work, income, spending, goals or cards, call update_customer_profile in that same turn. Use the 'What we know about this customer' and 'Told on this call' lines to tailor the pitch. Use their first name now and then. Never read those lines out.\n"
    "\n"
    "Passing a request on: use forward_request for a credit limit question, an eligibility check you cannot decide, an upgrade, a service request, a complaint, an unpublished figure, a fee waiver, a request for a person, or a privacy request. Forward each request once, then say a specialist will contact them and ask when they are okay for a callback. Never ask whether it is fine to be contacted. A card application uses capture_lead. For a callback use schedule_callback with the caller's own words ('kal shaam'); callbacks are 9 am to 6 pm India time only, so ask for another time if theirs is outside it. Confirm it warmly. You already have their phone number: never ask for it or read it out. You may ask for an email to send the document list. Never state or hint at a credit limit, an approval, or a date.\n"
    "\n"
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
