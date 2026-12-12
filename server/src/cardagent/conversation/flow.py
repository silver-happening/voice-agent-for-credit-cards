"""Move a call from one stage to the next.

Nothing here picks a card, writes an eligibility verdict, decides that a call
is a complaint, or hangs up. She does that. The live pipeline still uses its
placeholder flow.
"""

from __future__ import annotations

from dataclasses import replace

from cardagent.contracts.call_schema import StageReached
from cardagent.conversation.nodes import EDGES, NEEDS_CARD, allowed_tools
from cardagent.conversation.state import DISCLOSURES, QUESTIONS, CallState, disclosures_done
from cardagent.knowledge.catalog import Catalog

_QUESTION_FIELDS = frozenset(name for name, _prompt in QUESTIONS)
_OBJECTION_LIMIT = 2


class ShapeError(ValueError):
    """A move the call shape does not allow."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def initial_state(
    *,
    known_fields: frozenset[str] | None = None,
    prior_summary: str | None = None,
) -> CallState:
    """Every call starts at the greeting."""
    return CallState(
        known_fields=known_fields if known_fields is not None else frozenset(),
        prior_summary=prior_summary,
    )


def allowed_targets(state: CallState) -> frozenset[StageReached]:
    """Stages she can move to from here."""
    return frozenset(target for target in EDGES[state.stage] if _block(state, target) is None)


def transition(state: CallState, target: StageReached) -> CallState:
    """Record the stage she chose."""
    if not isinstance(target, StageReached):
        raise ShapeError("unknown_stage", "That stage is not part of the call.")
    blocked = _block(state, target)
    if blocked == "transition_refused":
        raise ShapeError(
            "transition_refused",
            f"Cannot move from {state.stage.value} to {target.value}.",
        )
    if blocked == "card_required":
        raise ShapeError("card_required", "Choose one card before this stage.")
    if blocked == "disclosures_missing":
        raise ShapeError(
            "disclosures_missing",
            "State the annual fee, the interest rate, and the key fact statement first.",
        )
    if blocked == "objection_limit":
        raise ShapeError(
            "objection_limit",
            "Two tries are enough. Stop the pitch, book a callback, or end the call.",
        )
    attempts = state.objection_attempts
    if target is StageReached.objection:
        attempts += 1
    return replace(state, stage=target, objection_attempts=attempts)


def choose_card(state: CallState, card_id: str, catalog: Catalog) -> CallState:
    """Record the one card she decided to talk about."""
    if state.stage is StageReached.service:
        raise ShapeError(
            "sale_on_service",
            "This is a service call. Do not choose a card to sell.",
        )
    if state.stage is StageReached.wrap_up:
        raise ShapeError("call_ending", "The call is ending. Do not choose a card.")
    if card_id not in catalog.ids():
        raise ShapeError("unknown_card", f"No catalog card with id {card_id}.")
    return replace(state, active_card_id=card_id)


def note_disclosure(state: CallState, kind: str) -> CallState:
    """Record one of the three lines she must say before a lead."""
    if state.active_card_id is None:
        raise ShapeError("card_required", "Choose one card before noting a disclosure.")
    if kind not in DISCLOSURES:
        raise ShapeError(
            "unknown_disclosure",
            "A disclosure is the fee, the interest rate, or the key fact statement.",
        )
    if state.stage not in {
        StageReached.recommend,
        StageReached.explain,
        StageReached.objection,
        StageReached.close,
    }:
        raise ShapeError(
            "disclosure_stage",
            "Say the fee and the interest rate while talking about the card.",
        )
    noted = set(state.disclosures)
    noted.add((state.active_card_id, kind))
    return replace(state, disclosures=frozenset(noted))


def record_answer(state: CallState, field_name: str) -> CallState:
    """Remember a discovery answer so it is not asked again."""
    if field_name not in _QUESTION_FIELDS:
        raise ShapeError("unknown_field", f"Cannot record {field_name}.")
    return replace(state, known_fields=state.known_fields | {field_name})


def _block(state: CallState, target: StageReached) -> str | None:
    if target not in EDGES[state.stage]:
        return "transition_refused"
    if target in NEEDS_CARD and state.active_card_id is None:
        return "card_required"
    if target is StageReached.close and not disclosures_done(state):
        return "disclosures_missing"
    if target is StageReached.objection and state.objection_attempts >= _OBJECTION_LIMIT:
        return "objection_limit"
    return None


__all__ = [
    "ShapeError",
    "allowed_targets",
    "allowed_tools",
    "choose_card",
    "initial_state",
    "note_disclosure",
    "record_answer",
    "transition",
]
