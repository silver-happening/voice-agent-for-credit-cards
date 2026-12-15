"""The stages of a call, which move is legal, and which tools each stage may use.

She chooses the card, the eligibility wording, whether this is a sale or a
complaint, and when to stop. Those choices are not tools here.
"""

from __future__ import annotations

from cardagent.contracts.call_schema import StageReached
from cardagent.conversation.state import QUESTIONS, CallState, disclosures_done

# Scoring and an eligibility verdict stay with her. They are not offered.
DECISION_TOOLS = frozenset({"recommend_cards", "check_eligibility"})

_FETCH = frozenset({"list_cards", "get_card_details"})
_SAVE = frozenset(
    {"update_customer_profile", "set_consent", "schedule_callback", "forward_request", "end_call"}
)

# Entering these stages needs one chosen card. Choosing the card is still hers.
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
    StageReached.greeting: _SAVE,
    StageReached.discovery: _FETCH | _SAVE,
    StageReached.recommend: _FETCH | _SAVE,
    StageReached.service: _FETCH | _SAVE,
    StageReached.explain: _FETCH | _SAVE,
    StageReached.objection: frozenset({"get_card_details"}) | _SAVE,
    StageReached.close: _FETCH | _SAVE | frozenset({"capture_lead"}),
    StageReached.wrap_up: frozenset({"end_call", "set_consent", "forward_request"}),
}

_TASKS: dict[StageReached, str] = {
    StageReached.greeting: (
        "The greeting has already been spoken. Listen, then choose the next stage: "
        "a few questions, one card, a service request, or an explanation. "
        "Do not ask for a detail that is already known, and do not greet again."
    ),
    StageReached.discovery: (
        "Answer what the caller just asked first, in a sentence or two. "
        "If it is a service request or a complaint, move to the service stage. "
        "Otherwise ask one missing question, then wait. "
        "When you have enough, choose one card."
    ),
    StageReached.recommend: (
        "You choose which one card to talk about. Use catalog figures only. "
        "Two or three short sentences. Do not say they are approved."
    ),
    StageReached.service: (
        "This is a service request or a complaint. Answer what the catalog or the "
        "knowledge base covers. For anything you cannot do on the call, use "
        "forward_request. Do not pitch a card and do not open an application."
    ),
    StageReached.explain: (
        "Answer from the catalog. State the annual fee, the interest rate, and that "
        "the key fact statement will be shared, before any contact details. "
        "You choose how to say whether they may qualify. Never say they are approved."
    ),
    StageReached.objection: (
        "Acknowledge what they said. Answer with a catalog figure. "
        "One gentle next step. After two tries, stop the pitch."
    ),
    StageReached.close: (
        "The fee, the interest rate, and the key fact statement are already said. "
        "Do not ask for or read back the phone number: it is already on the record. "
        "Save a lead only if they agree to be contacted, "
        "or book a callback between 9am and 6pm India time, or stop."
    ),
    StageReached.wrap_up: (
        "The caller is done. Thank them in one or two short sentences, then end the call."
    ),
}


def allowed_tools(stage: StageReached) -> frozenset[str]:
    """Tool names this stage may call. Decision tools are never included."""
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
            parts.append(upcoming[1])
    if state.active_card_id and state.stage in {
        StageReached.recommend,
        StageReached.explain,
        StageReached.objection,
        StageReached.close,
    }:
        name = card_name or state.active_card_id
        parts.append(f"The card is {name}.")
    if state.stage is StageReached.explain and not disclosures_done(state):
        parts.append("Those three lines are not all said yet.")
    if state.stage is StageReached.objection:
        parts.append(f"This is attempt {state.objection_attempts} of 2.")
    return " ".join(parts)
