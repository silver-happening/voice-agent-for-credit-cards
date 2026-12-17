"""The stages of a call, which move is legal, and which tools each stage may use.

She chooses whether this is a sale or a complaint, the eligibility wording, and when
to stop. Those choices are not tools here. Which card fits is different: she maps what
the caller wants to benefit tags and ``recommend_cards`` ranks the catalog in code, so
the same needs always give the same card. She pitches the card it puts first.
"""

from __future__ import annotations

from cardagent.contracts.call_schema import StageReached
from cardagent.conversation.state import QUESTIONS, CallState, disclosures_done

# An eligibility verdict stays with her. It is not offered. Card ranking is, below.
DECISION_TOOLS = frozenset({"check_eligibility"})

_FETCH = frozenset({"list_cards", "get_card_details"})
# Ranks the catalog for the needs she names. Only the stages that pick a card get it.
_MATCH = frozenset({"recommend_cards"})
# Answers a general question (not about one card) from the customer FAQ list.
_FAQ = frozenset({"search_faqs"})
_SAVE = frozenset(
    {"update_customer_profile", "set_consent", "schedule_callback", "forward_request", "end_call"}
)

# Entering these stages needs one chosen card, the one recommend_cards ranked first.
NEEDS_CARD = frozenset({StageReached.explain, StageReached.objection, StageReached.close})

EDGES: dict[StageReached, frozenset[StageReached]] = {
    StageReached.greeting: frozenset(
        {
            StageReached.discovery,
            StageReached.recommend,
            StageReached.service,
            StageReached.explain,
        }
    ),
    StageReached.discovery: frozenset(
        {StageReached.recommend, StageReached.service, StageReached.explain}
    ),
    StageReached.recommend: frozenset(
        {StageReached.explain, StageReached.objection, StageReached.service}
    ),
    StageReached.service: frozenset({StageReached.wrap_up, StageReached.discovery}),
    StageReached.explain: frozenset(
        {StageReached.objection, StageReached.close, StageReached.recommend}
    ),
    StageReached.objection: frozenset(
        {StageReached.explain, StageReached.close, StageReached.wrap_up}
    ),
    StageReached.close: frozenset({StageReached.wrap_up, StageReached.explain}),
    StageReached.wrap_up: frozenset(),
}
# The caller may say goodbye at any point, so every stage can move to wrap_up.
for _stage, _targets in list(EDGES.items()):
    if _stage is not StageReached.wrap_up:
        EDGES[_stage] = _targets | {StageReached.wrap_up}

TOOLS: dict[StageReached, frozenset[str]] = {
    StageReached.greeting: _SAVE | _FAQ,
    StageReached.discovery: _FETCH | _MATCH | _FAQ | _SAVE,
    StageReached.recommend: _FETCH | _MATCH | _FAQ | _SAVE,
    StageReached.service: _FETCH | _FAQ | _SAVE,
    StageReached.explain: _FETCH | _FAQ | _SAVE,
    StageReached.objection: frozenset({"get_card_details"}) | _FAQ | _SAVE,
    StageReached.close: _FETCH | _FAQ | _SAVE | frozenset({"capture_lead"}),
    StageReached.wrap_up: frozenset({"end_call", "set_consent", "forward_request"}),
}

# What move_stage tells her about each stage she can move to: when to pick it.
STAGE_GUIDE: dict[StageReached, str] = {
    StageReached.discovery: (
        "the caller has not yet said what they want from a card (benefits, or what they "
        "spend on). Use it to ask one question about that."
    ),
    StageReached.recommend: (
        "the caller has said what they want from a card, or changes what they want. "
        "Call recommend_cards, then pitch the card it puts first. Pass its card_id."
    ),
    StageReached.explain: (
        "the caller asks about the card you pitched, or names a card. Pass card_id."
    ),
    StageReached.objection: (
        "the caller pushes back on the card (fee, interest rate, not sure). Pass card_id."
    ),
    StageReached.close: (
        "the caller wants to apply or go ahead. Pass card_id. Refused until annual_fee, "
        "interest_rate and kfs_mitc have all been said."
    ),
    StageReached.service: (
        "the caller has a service request or a complaint (lost card, dispute, limit, "
        "closure, address change). No card pitch."
    ),
    StageReached.wrap_up: (
        "the caller says goodbye, says stop or not interested, or the call is done. "
        "Then say one short goodbye and call end_call."
    ),
}

_TASKS: dict[StageReached, str] = {
    StageReached.greeting: (
        "The greeting has already been spoken. Listen, then call move_stage: "
        "to recommend if the caller already says what they want from a card, to discovery "
        "if not, to service for a service request or complaint, to explain if they name a "
        "card, to wrap_up if they want to stop. "
        "Do not ask for a detail that is already known, and do not greet again."
    ),
    StageReached.discovery: (
        "Answer what the caller just asked first, in a sentence or two. "
        "If it is a service request or a complaint, call move_stage to service. "
        "Otherwise count what the caller has told you they want from a card: a benefit, "
        "or what they spend on. recommend_cards lists the tags. "
        "If they have named two or more, do not ask anything else. Call recommend_cards "
        "now with those tags, then call move_stage to recommend. "
        "If they have named one or none, ask one easy question about what they want from "
        "a card, then wait. Call recommend_cards only once they have named two or more. "
        "You never pick a card yourself: only recommend_cards does."
    ),
    StageReached.recommend: (
        "Call recommend_cards with tags for what the caller wants, and talk about the card "
        "it puts first. Do not pick a different card, and do not read tag names aloud. "
        "Say why it fits in your own words. Pass that card_id to move_stage. If they "
        "change what they want, call recommend_cards again. If it returns no cards, ask "
        "what else matters to them. Use catalog figures only. Two or three short "
        "sentences. Do not say they are approved."
    ),
    StageReached.service: (
        "This is a service request or a complaint. Answer what the catalog or the "
        "knowledge base covers. For anything you cannot do on the call, use "
        "forward_request. Do not pitch a card and do not open an application."
    ),
    StageReached.explain: (
        "Answer only the question the caller just asked, from the catalog, using what the "
        "call so far already covers. Start with the answer itself: do not open by "
        "restating the card, its rewards, or its fees unless they asked for them again. "
        "If they ask a follow-up, give the one new fact. If the detail is not in the card "
        "figures and you have not said it yet, call get_card_details for just that field. "
        "You choose how to say whether they may qualify. Never say they are approved."
    ),
    StageReached.objection: (
        "Acknowledge what they said. Answer with a catalog figure. "
        "One gentle next step. After two tries, stop the pitch."
    ),
    StageReached.close: (
        "The fee, the interest rate, and the key fact statement are already said. "
        "Do not ask for or read back the phone number: it is already on the record. "
        "If they want to apply, ask for their full name if you do not have it, then call "
        "capture_lead. If they are not ready, offer a callback: ask only for a time "
        "between 9am and 6pm India time, then call schedule_callback. Ask for neither "
        "twice."
    ),
    StageReached.wrap_up: (
        "The caller is done. Thank them in one or two short sentences, then end the call."
    ),
}


_NO_REPEAT = (
    "Whatever the stage: read the call so far first, for your reply and for any tool "
    "call. Use what the caller already told you; never ask for it again. Never repeat a "
    "question, a statement or a disclosure that is already there. Answer what they just "
    "said, then add only what is new. Stay on the card and the caller's request; do not "
    "bring up other topics."
)


_FAQ_HINT = (
    "If the caller asks something general that is not about one card (applying, documents, "
    "approval, credit score, interest, paying a bill, a lost card, staying safe), call "
    "search_faqs and answer in your own words from what it returns."
)


def allowed_tools(stage: StageReached) -> frozenset[str]:
    """Tool names this stage may call. Eligibility verdicts are never included."""
    return TOOLS[stage]


def next_question(state: CallState) -> tuple[str, str] | None:
    """The first still-blank discovery question, or none."""
    for field_name, prompt in QUESTIONS:
        if field_name not in state.known_fields:
            return field_name, prompt
    return None


def task_message(state: CallState, *, card_name: str | None = None) -> str:
    """What this stage asks her to do, plus the facts already on the call."""
    parts = [_TASKS[state.stage]]
    if state.stage is not StageReached.wrap_up:
        parts.append(_FAQ_HINT)
    if state.prior_summary and state.stage is StageReached.greeting:
        parts.append(f"Last call: {state.prior_summary}")
    if state.known_fields and state.stage in {StageReached.greeting, StageReached.discovery}:
        known = ", ".join(sorted(state.known_fields))
        parts.append(f"Already known: {known}.")
    if state.stage is StageReached.discovery:
        upcoming = next_question(state)
        if upcoming is None:
            parts.append("No discovery questions are left.")
        else:
            parts.append(
                "Ask at most one question this turn, and none if the caller just asked "
                f"something. Only after the card is chosen, if it still helps: {upcoming[1]}"
            )
    if state.active_card_id and state.stage in {
        StageReached.recommend,
        StageReached.explain,
        StageReached.objection,
        StageReached.close,
    }:
        name = card_name or state.active_card_id
        parts.append(f"The card is {name}.")
    if state.stage is StageReached.explain:
        if disclosures_done(state):
            parts.append(
                "The fee, the interest rate, and the key fact statement are already said. "
                "Do not say them again."
            )
        else:
            parts.append(
                "Before any contact details, the annual fee, the interest rate, and the key "
                "fact statement must be said once. Say only the ones not said yet, and "
                "pass them in said when you call move_stage."
            )
    if state.stage is StageReached.objection:
        parts.append(f"This is attempt {state.objection_attempts} of 2.")
    parts.append(_NO_REPEAT)
    return " ".join(parts)
