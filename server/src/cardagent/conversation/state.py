"""Where a call is. The caller chooses the next stage. This object only records it."""

from __future__ import annotations

from dataclasses import dataclass

from cardagent.contracts.call_schema import StageReached

# Said before a lead. The same three the lead save already requires.
DISCLOSURES = ("annual_fee", "interest_rate", "kfs_mitc")

# Asked once, and only while they are still blank. Name and phone wait until close.
QUESTIONS: tuple[tuple[str, str], ...] = (
    ("age_band", "Ask their age band."),
    (
        "employment_type",
        "Ask whether they are salaried, self-employed, a student, retired, or a homemaker.",
    ),
    ("income_band_annual", "Ask their annual income band."),
    ("credit_score_band", "Ask their credit score band, if they know it."),
    ("monthly_spend_band", "Ask about how much they spend on a card in a month."),
    ("spend_categories", "Ask what they mostly spend on."),
    ("goals", "Ask what they want from a card."),
    ("existing_cards", "Ask which cards they already hold."),
)


@dataclass(frozen=True)
class CallState:
    """One call's place in the shape.

    ``active_card_id`` is the card she chose. ``disclosures`` records which of
    the three lines she has already said for a card. ``known_fields`` are
    profile details already filled, so discovery does not ask them again.
    """

    stage: StageReached = StageReached.greeting
    active_card_id: str | None = None
    disclosures: frozenset[tuple[str, str]] = frozenset()
    objection_attempts: int = 0
    known_fields: frozenset[str] = frozenset()
    prior_summary: str | None = None


def disclosures_done(state: CallState) -> bool:
    """True when the fee, the interest rate, and the key fact statement were said."""
    card_id = state.active_card_id
    if card_id is None:
        return False
    said = {kind for saved_id, kind in state.disclosures if saved_id == card_id}
    return set(DISCLOSURES) <= said
