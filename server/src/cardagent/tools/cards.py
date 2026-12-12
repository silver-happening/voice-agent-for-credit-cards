"""Fetch catalog cards. This does not choose one or judge eligibility.

Amounts are rupees. A null amount means the public page did not publish it.
Catalog order is kept. A query only filters. It does not rank.
"""

from __future__ import annotations

from typing import Any

from cardagent.contracts.card_product_schema import CardProduct
from cardagent.contracts.money_schema import Money
from cardagent.knowledge.catalog import Catalog

_LIMIT = 10


def list_cards(
    catalog: Catalog,
    *,
    query: str | None = None,
    limit: int = _LIMIT,
) -> dict[str, Any]:
    """Return matching cards in catalog order."""
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= _LIMIT:
        return _fail("invalid_limit", "limit must be a whole number from 1 to 10.")
    tokens: list[str] = []
    if query is not None:
        if not isinstance(query, str) or not query.strip():
            return _fail("invalid_query", "query must be a non-empty string, or omit it.")
        tokens = query.casefold().split()
    cards = [card_record(card) for card in catalog.all() if _matches(card, tokens)]
    return {"ok": True, "data": {"cards": cards[:limit]}}


def get_card_details(
    catalog: Catalog,
    card_id: str,
    fields: list[str] | None = None,
) -> dict[str, Any]:
    """Return one card, or the named fields of that card."""
    if card_id not in catalog.ids():
        return _fail(
            "unknown_card",
            f"No catalog card with id {card_id}. Call list_cards to see the ids.",
        )
    record = card_record(catalog.get(card_id))
    if fields is None:
        return {"ok": True, "data": {"card": record}}
    if (
        not isinstance(fields, list)
        or not fields
        or any(not isinstance(name, str) or not name.strip() for name in fields)
    ):
        return _fail("invalid_fields", "fields must be a list of field names, or omit it.")
    unknown = [name for name in fields if name not in record]
    if unknown:
        known = ", ".join(record)
        missing = ", ".join(unknown)
        return _fail("unknown_field", f"Unknown field {missing}. Use one of: {known}.")
    return {"ok": True, "data": {"card": {name: record[name] for name in fields}}}


def card_record(card: CardProduct) -> dict[str, Any]:
    """Spoken figures for one card. No recommendation and no eligibility verdict."""
    waiver = card.annual_fee_waiver
    lounge = card.lounge_access
    rules = card.eligibility
    return {
        "id": card.id,
        "name": card.name,
        "tier": card.tier.value,
        "joining_fee_inr": _rupees(card.joining_fee),
        "annual_fee_inr": _rupees(card.annual_fee),
        "annual_fee_waiver_spend_inr": None if waiver is None else _rupees(waiver.spend_threshold),
        "interest_rate_monthly_pct": _pct(card.interest_rate_monthly_pct),
        "interest_rate_annual_pct": _pct(card.interest_rate_annual_pct),
        "forex_markup_pct": _pct(card.forex_markup_pct),
        "rewards": [
            {"category": rule.category, "rate": rule.rate, "unit": rule.unit.value}
            for rule in card.rewards
        ],
        "lounge_domestic_per_year": None if lounge is None else lounge.domestic_per_year,
        "lounge_international_per_year": None if lounge is None else lounge.international_per_year,
        "published_eligibility": {
            "min_age": rules.min_age,
            "max_age": rules.max_age,
            "min_income_annual_inr": _rupees(rules.min_income_annual),
            "employment_types": [item.value for item in rules.employment_types],
            "requires_fd": bool(rules.requires_fd),
        },
        "highlights": [item.root for item in card.highlights],
        "highlights_hi": [item.root for item in card.highlights_hi],
    }


def _matches(card: CardProduct, tokens: list[str]) -> bool:
    if not tokens:
        return True
    parts = [card.id, card.name, card.tier.value]
    parts.extend(rule.category for rule in card.rewards)
    parts.extend(item.root for item in card.target_segments)
    parts.extend(item.root for item in card.highlights)
    blob = " ".join(parts).casefold()
    return all(token in blob for token in tokens)


def _rupees(money: Money | None) -> float | None:
    if money is None:
        return None
    rupees = money.amount_minor / 100
    if rupees == int(rupees):
        return float(int(rupees))
    return rupees


def _pct(value: object) -> float | None:
    if value is None:
        return None
    root = getattr(value, "root", value)
    if isinstance(root, bool) or not isinstance(root, int | float):
        return None
    return float(root)


def _fail(code: str, message: str) -> dict[str, Any]:
    return {"ok": False, "error": {"code": code, "message_for_agent": message}}
