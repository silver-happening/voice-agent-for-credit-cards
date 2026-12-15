"""Choose the card a record already points at.

The rules are general. An offer on the record is read out. A record with no
file, no usable income, or a score under 650 goes to the most accessible entry
card in the catalog, with a callback and no approval. Holding an HDFC card
does not block a new one. A service request or a complaint is not a pitch.
A card is only chosen from spend when its published income floor fits the
income band on the record; a card with no published floor (invitation only)
is never chosen from spend.
Persona names and ``expected_*`` fields are ignored.

``match_cards`` is the second entry point, for a live call. The caller states what they want,
the model maps it to benefit tags, and this ranks the catalog by tag overlap. The same tags
always give the same order.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal, cast

from cardagent.contracts.card_product_schema import CardProduct
from cardagent.knowledge.catalog import Catalog
from cardagent.knowledge.tags import load_vocabulary

Outcome = Literal["lead", "callback", "upgrade_consent", "info_only"]
OfferKind = Literal["new_card", "upgrade", "fd_path"]

_IGNORED_KEYS = frozenset({"blurb", "asked_live"})
_HIGH_INCOME = frozenset({"12-25L", "25L+"})
_HIGH_SPEND = frozenset({"25-50k", "50-100k", "100k+"})
_TOKEN_SKIP = frozenset({"hdfc", "plus", "card", "bank", "gold"})
# Lower edge of each income band, in rupees a year. A card fits when its published
# income floor is at or below this edge, so a band is never read as the top of its range.
_BAND_FLOOR_INR: dict[str, int] = {
    "<3L": 0,
    "3-6L": 300_000,
    "6-12L": 600_000,
    "12-25L": 1_200_000,
    "25L+": 2_500_000,
}


@dataclass(frozen=True, slots=True)
class Recommendation:
    """What the record supports saying next."""

    card_id: str | None
    outcome: Outcome
    kind: OfferKind | None
    pitched: bool
    fit_reasons: tuple[str, ...]
    refusal: str | None = None


def recommend(record: Mapping[str, object], catalog: Catalog) -> Recommendation:
    """Return the card and next step for one screen-pop record."""
    clean = {
        key: value
        for key, value in record.items()
        if key not in _IGNORED_KEYS and not str(key).startswith("expected_")
    }
    profile = clean.get("profile")
    fields: Mapping[str, object] = profile if isinstance(profile, Mapping) else {}
    open_case = clean.get("open_case")
    if isinstance(open_case, Mapping) and open_case.get("type") in {"service", "complaint"}:
        card_id = _service_card_id(fields, catalog)
        reasons: tuple[str, ...] = ("Open service or complaint. Do not pitch a card.",)
        if card_id is not None:
            reasons = (
                "Open service or complaint. Do not pitch a card.",
                f"The card already in view is {card_id}.",
            )
        return Recommendation(
            card_id=card_id,
            outcome="info_only",
            kind=None,
            pitched=False,
            fit_reasons=reasons,
            refusal="service_call",
        )

    offer = clean.get("offer")
    if isinstance(offer, Mapping) and offer.get("card_id") and offer.get("kind"):
        return _from_offer(offer, fields, catalog)

    if _thin_file(fields):
        entry = _accessible_entry_card(fields, catalog)
        return Recommendation(
            card_id=None if entry is None else entry.id,
            outcome="callback",
            kind=None if entry is None else "new_card",
            pitched=entry is not None,
            fit_reasons=(
                "No file, no usable income, or a score under 650. Offer the most accessible "
                "entry card and book a callback. This is not an approval.",
            ),
            refusal=None,
        )

    scored = _score_card(fields, catalog)
    if scored is None:
        return Recommendation(
            card_id=None,
            outcome="callback",
            kind=None,
            pitched=False,
            fit_reasons=("Not enough on the record to score a card.",),
            refusal=None,
        )
    return Recommendation(
        card_id=scored.id,
        outcome=_outcome_for_new_card(fields),
        kind="new_card",
        pitched=True,
        fit_reasons=_fit_reasons(fields, scored),
        refusal=None,
    )


def _from_offer(
    offer: Mapping[str, object],
    fields: Mapping[str, object],
    catalog: Catalog,
) -> Recommendation:
    card_id = str(offer["card_id"])
    kind = str(offer["kind"])
    catalog.get(card_id)
    if kind == "upgrade":
        outcome: Outcome = "upgrade_consent"
        reasons = (f"Upgrade offer for {card_id}. Needs explicit consent.",)
    elif kind == "fd_path":
        outcome = "callback"
        reasons = (f"Fixed-deposit offer for {card_id}. This is not an approval.",)
    elif kind == "new_card":
        outcome = _outcome_for_new_card(fields)
        reasons = (f"Offer on the record is {card_id}.",)
    else:
        raise ValueError(f"Unknown offer kind: {kind}")
    offer_kind = cast(OfferKind, kind)
    return Recommendation(
        card_id=card_id,
        outcome=outcome,
        kind=offer_kind,
        pitched=True,
        fit_reasons=reasons,
        refusal=None,
    )


def _thin_file(fields: Mapping[str, object]) -> bool:
    score = fields.get("credit_score_band")
    income = fields.get("income_band_annual")
    if score in (None, "none", "<650"):
        return True
    return income is None or income == "<3L"


def _outcome_for_new_card(fields: Mapping[str, object]) -> Outcome:
    if fields.get("employment_type") == "retired":
        return "info_only"
    existing = _existing_cards(fields)
    ready = (
        fields.get("employment_type") == "salaried"
        and fields.get("credit_score_band") == "750+"
        and fields.get("income_band_annual") in _HIGH_INCOME
        and fields.get("monthly_spend_band") in _HIGH_SPEND
        and len(existing) < 2
    )
    if ready:
        return "lead"
    return "callback"


def _existing_cards(fields: Mapping[str, object]) -> list[str]:
    raw = fields.get("existing_cards")
    if not isinstance(raw, list):
        return []
    return [str(item) for item in raw]


def _service_card_id(fields: Mapping[str, object], catalog: Catalog) -> str | None:
    held = _held_card_id(_existing_cards(fields), catalog)
    if held is not None:
        return held
    scored = _score_card(fields, catalog)
    if scored is None:
        return None
    return scored.id


def _match_tokens(card_id: str) -> list[str]:
    return [part for part in card_id.split("-") if part not in _TOKEN_SKIP and len(part) >= 5]


def _held_card_id(existing: list[str], catalog: Catalog) -> str | None:
    blob = " ".join(existing).lower()
    best: tuple[int, str] | None = None
    for card in catalog.all():
        for token in _match_tokens(card.id):
            if token in blob and (best is None or len(token) > best[0]):
                best = (len(token), card.id)
    if best is None:
        return None
    return best[1]


def _segment_name(item: object) -> str:
    root = getattr(item, "root", None)
    if isinstance(root, str):
        return root
    return str(item)


def _income_floor(card: CardProduct) -> int | None:
    floor = card.eligibility.min_income_annual
    if floor is None:
        return None
    return floor.amount_minor // 100


def _fits_income(card: CardProduct, fields: Mapping[str, object]) -> bool:
    """True when the card publishes an income floor and the record's band clears it."""
    floor = _income_floor(card)
    if floor is None:
        return False
    band = fields.get("income_band_annual")
    edge = _BAND_FLOOR_INR.get(str(band)) if band is not None else None
    return edge is None or floor <= edge


def _spends(fields: Mapping[str, object]) -> set[str]:
    raw = fields.get("spend_categories")
    return {str(item) for item in raw} if isinstance(raw, list) else set()


def _score_card(fields: Mapping[str, object], catalog: Catalog) -> CardProduct | None:
    spends = _spends(fields)
    best_rank: tuple[int, float] | None = None
    chosen: CardProduct | None = None
    for card in catalog.all():
        if card.eligibility.requires_fd or not _fits_income(card, fields):
            continue
        segments = {_segment_name(item) for item in card.target_segments}
        if not segments:
            continue
        overlap = len(spends & segments)
        if overlap <= 0:
            continue
        rank = (overlap, overlap / len(segments))
        if best_rank is None or rank > best_rank:
            best_rank = rank
            chosen = card
    if chosen is not None:
        return chosen
    return _accessible_entry_card(fields, catalog)


def _accessible_entry_card(fields: Mapping[str, object], catalog: Catalog) -> CardProduct | None:
    """The entry card with the lowest published income floor.

    Spend overlap comes first, then the lowest floor, then the lowest joining fee, then
    catalog order. Cards with no published floor are skipped.
    """
    spends = _spends(fields)
    best: tuple[int, int, int] | None = None
    chosen: CardProduct | None = None
    for card in catalog.all():
        floor = _income_floor(card)
        if card.tier.value != "entry" or card.eligibility.requires_fd or floor is None:
            continue
        overlap = len(spends & {_segment_name(item) for item in card.target_segments})
        joining = card.joining_fee.amount_minor if card.joining_fee is not None else 10**12
        rank = (-overlap, floor, joining)
        if best is None or rank < best:
            best = rank
            chosen = card
    return chosen


def _fit_reasons(fields: Mapping[str, object], card: CardProduct) -> tuple[str, ...]:
    raw = fields.get("spend_categories")
    spends = {str(item) for item in raw} if isinstance(raw, list) else set()
    matched = sorted(spends & {_segment_name(item) for item in card.target_segments})
    if matched:
        return (f"Spend matches {', '.join(matched)}.",)
    return ("Entry card. The record did not match a narrower spend segment.",)


_MAX_MATCHES = 5
_NO_FEE = 10**12


def match_cards(
    catalog: Catalog,
    needs: object,
    *,
    income_band: str | None = None,
    limit: int = 3,
) -> dict[str, Any]:
    """Rank cards by how many of the caller's needs their benefit tags cover.

    A card is a candidate when it is not fixed-deposit backed, publishes an income floor
    (invitation-only cards never show up) and, when an income band is given, that floor
    is at or below the band's lower edge. Ranking is the number of needs matched, then the
    lower annual fee, then catalog order, so equal needs always give equal results.
    """
    vocabulary = load_vocabulary()
    if not isinstance(needs, list) or not needs or not all(isinstance(n, str) for n in needs):
        return _refuse("invalid_needs", "Send needs as a non-empty list of tags.")
    unknown = [tag for tag in needs if tag not in vocabulary]
    if unknown:
        valid = ", ".join(vocabulary)
        return _refuse("unknown_tag", f"Unknown tag {', '.join(unknown)}. Use only: {valid}.")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= _MAX_MATCHES:
        return _refuse("invalid_limit", f"limit must be a whole number from 1 to {_MAX_MATCHES}.")
    if income_band is not None and income_band not in _BAND_FLOOR_INR:
        return _refuse("invalid_income_band", "income_band_annual is not a known band.")
    wanted = list(dict.fromkeys(needs))
    fields: dict[str, object] = {} if income_band is None else {"income_band_annual": income_band}
    ranked: list[tuple[tuple[int, int, int], CardProduct, list[str]]] = []
    for position, card in enumerate(catalog.all()):
        if card.eligibility.requires_fd or not _fits_income(card, fields):
            continue
        have = {tag.root for tag in card.benefit_tags}
        matched = [tag for tag in wanted if tag in have]
        if not matched:
            continue
        fee = card.annual_fee.amount_minor if card.annual_fee is not None else _NO_FEE
        ranked.append(((-len(matched), fee, position), card, matched))
    ranked.sort(key=lambda row: row[0])
    cards = [
        {
            "card_id": card.id,
            "name": card.name,
            "matched_tags": matched,
            "missing_tags": [tag for tag in wanted if tag not in matched],
            "fit": _fit_line(matched, wanted),
        }
        for _, card, matched in ranked[:limit]
    ]
    return {"ok": True, "data": {"needs": wanted, "cards": cards}}


def _fit_line(matched: list[str], wanted: list[str]) -> str:
    said = ", ".join(tag.replace("_", " ") for tag in matched)
    line = f"Covers {len(matched)} of {len(wanted)}: {said}."
    missing = [tag.replace("_", " ") for tag in wanted if tag not in matched]
    if missing:
        line += f" Does not cover: {', '.join(missing)}."
    return line


def _refuse(code: str, message: str) -> dict[str, Any]:
    return {"ok": False, "error": {"code": code, "message_for_agent": message}}


_GENERIC_WORDS = frozenset(
    {"hdfc", "plus", "card", "bank", "gold", "club", "black", "play", "credit"}
)
# How a caller or a transcript may say a card name that the id does not spell.
_ALIASES: dict[str, tuple[str, ...]] = {
    "hdfc-moneyback-plus": ("money back",),
    "hdfc-indianoil": ("indian oil",),
    "hdfc-tata-neu-infinity": ("tata neu",),
    "hdfc-swiggy-ornge": ("orange", "swiggy"),
    "hdfc-diners-club-black": ("diners club",),
    "hdfc-pixel-play": ("pixel",),
}


def named_cards(text: str, catalog: Catalog) -> set[str]:
    """Ids of catalog cards the caller's words name, such as "tell me about Millennia"."""
    lowered = text.casefold()
    found: set[str] = set()
    for card in catalog.all():
        keys = [part for part in card.id.split("-") if part not in _GENERIC_WORDS]
        keys.extend(_ALIASES.get(card.id, ()))
        if any(re.search(rf"(?<![a-z0-9]){re.escape(key)}(?![a-z0-9])", lowered) for key in keys):
            found.add(card.id)
    return found
