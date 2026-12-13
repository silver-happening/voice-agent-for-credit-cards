"""Load the HDFC card catalog and render the figures the agent may say.

Exact fees live here, not in retrieval. ``allowed_numbers`` is the set a later
fact check compares against. A null fee stays null; the spoken line says a
specialist will confirm it.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from cardagent.contracts.card_product_schema import CardProduct

PROTOTYPE_LABEL = (
    "Concept prototype built for HDFC Bank — not a live HDFC service. "
    "Product details are from public sources as of 2026-12-14."
)

_NUMBER = re.compile(r"\d+(?:,\d+)*(?:\.\d+)?")
_SKIP_KEYS = frozenset(
    {
        "id",
        "name",
        "tier",
        "network",
        "category",
        "unit",
        "period",
        "currency",
        "highlights",
        "highlights_hi",
        "key_disclosures",
        "note",
        "welcome_benefit",
        "target_segments",
        "source_urls",
        "as_of",
        "last_updated",
        "residency",
        "employment_types",
    }
)


def repo_root() -> Path:
    """Monorepo root, four levels above this file."""
    return Path(__file__).resolve().parents[4]


def default_catalog_path() -> Path:
    override = os.environ.get("CATALOG_PATH")
    if override:
        return Path(override)
    return repo_root() / "data" / "catalog" / "cards.json"


@dataclass(frozen=True, slots=True)
class NormalizedNumber:
    """One figure the agent is allowed to speak for a card.

    ``value`` is rupees for money, the percent for a rate, or a plain count.
    """

    kind: Literal["money_rupees", "percent", "count"]
    value: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", _canon(self.value))


def _canon(value: float) -> float:
    rounded = round(float(value), 4)
    if rounded == int(rounded):
        return float(int(rounded))
    return rounded


def extract_spoken_numbers(text: str) -> list[float]:
    """Pull rupee amounts, percents, and other numbers out of spoken text.

    The prototype date is not a product figure, so that sentence is ignored.
    """
    cleaned = text.replace(PROTOTYPE_LABEL, " ")
    found: list[float] = []
    for match in _NUMBER.finditer(cleaned):
        found.append(_canon(float(match.group(0).replace(",", ""))))
    return found


def _walk_numbers(node: object, found: set[float]) -> None:
    if isinstance(node, dict):
        minor = node.get("amount_minor")
        if isinstance(minor, int) and "currency" in node:
            found.add(_canon(minor / 100))
        for key, value in node.items():
            if key in _SKIP_KEYS or key == "amount_minor":
                continue
            if isinstance(value, bool):
                continue
            if isinstance(value, int | float):
                found.add(_canon(float(value)))
            else:
                _walk_numbers(value, found)
        return
    if isinstance(node, list):
        for item in node:
            _walk_numbers(item, found)


def _text_blob(card: CardProduct) -> str:
    chunks: list[str] = []
    if card.note:
        chunks.append(card.note)
    if card.welcome_benefit:
        chunks.append(card.welcome_benefit)
    chunks.extend(item.root for item in card.key_disclosures)
    chunks.extend(item.root for item in card.highlights)
    return "\n".join(chunks)


def _money_text(value: object) -> str:
    if not isinstance(value, dict):
        return "not published"
    minor = value.get("amount_minor")
    if not isinstance(minor, int):
        return "not published"
    rupees = minor / 100
    if rupees == int(rupees):
        return f"₹{int(rupees)}"
    return f"₹{rupees}"


def _pct_text(value: object) -> str:
    if not isinstance(value, int | float):
        return "not published"
    number = float(value)
    if number == int(number):
        return f"{int(number)}%"
    return f"{number}%"


def _gap_sentence(data: dict[str, object]) -> str:
    missing: list[str] = []
    for key, label in (
        ("joining_fee", "joining fee"),
        ("annual_fee", "annual fee"),
        ("interest_rate_monthly_pct", "monthly interest"),
        ("forex_markup_pct", "forex markup"),
    ):
        if data.get(key) is None:
            missing.append(label)
    if not missing:
        return ""
    joined = ", ".join(missing)
    return (
        f"{joined.capitalize()} is not one published figure on this card, "
        "so a specialist will confirm it."
    )


class Catalog:
    """In-memory card catalog."""

    def __init__(self, cards: list[CardProduct]) -> None:
        seen: set[str] = set()
        for card in cards:
            if card.id in seen:
                raise ValueError(f"Duplicate card id: {card.id}")
            seen.add(card.id)
        self._cards = list(cards)
        self._by_id = {card.id: card for card in cards}

    def get(self, card_id: str) -> CardProduct:
        try:
            return self._by_id[card_id]
        except KeyError as exc:
            raise KeyError(f"Unknown card id: {card_id}") from exc

    def all(self) -> list[CardProduct]:
        return list(self._cards)

    def ids(self) -> set[str]:
        return set(self._by_id)

    def fact_sheet(self, card_id: str) -> str:
        """Spoken briefing for one card. Kept near 300 tokens."""
        card = self.get(card_id)
        data = card.model_dump(mode="json")
        parts = [f"{card.name}."]
        parts.extend(item.root for item in card.highlights)
        gap = _gap_sentence(data)
        if gap:
            parts.append(gap)
        parts.append(PROTOTYPE_LABEL)
        return " ".join(parts)

    def compact_prompt(self) -> str:
        """Every card, short enough to cache in the system prompt."""
        lines = [
            PROTOTYPE_LABEL,
            "Use only these figures. If a figure says not published, a specialist will confirm it.",
        ]
        for card in self._cards:
            lines.append(self._compact_line(card))
        return "\n".join(lines)

    def allowed_numbers(self, card_ids: list[str]) -> set[NormalizedNumber]:
        """Figures a fact check may accept for these cards.

        An empty ``card_ids`` list means every card in the catalog.
        """
        selected = self._cards if not card_ids else [self.get(card_id) for card_id in card_ids]
        found: set[float] = set()
        for card in selected:
            data = card.model_dump(mode="json")
            _walk_numbers(data, found)
            if any(item.get("unit") == "points_per_100" for item in data.get("rewards", [])):
                found.add(_canon(100))
            for number in extract_spoken_numbers(_text_blob(card)):
                found.add(number)
        numbers: set[NormalizedNumber] = set()
        for value in found:
            numbers.add(NormalizedNumber("count", value))
        return numbers

    def allowed_values(self, card_ids: list[str]) -> set[float]:
        return {item.value for item in self.allowed_numbers(card_ids)}

    def structured_values(self, card_id: str) -> set[float]:
        """Numeric JSON fields only, not free text."""
        data = self.get(card_id).model_dump(mode="json")
        found: set[float] = set()
        _walk_numbers(data, found)
        rewards = data.get("rewards", [])
        if isinstance(rewards, list) and any(
            isinstance(item, dict) and item.get("unit") == "points_per_100" for item in rewards
        ):
            found.add(_canon(100))
        return found

    def resolve_fact(self, ref: str) -> object:
        """Resolve ``card_id.field`` to a published value. Null is an error."""
        card_id, separator, path = ref.partition(".")
        if not separator or not path or not card_id:
            raise KeyError(ref)
        current: object = self.get(card_id).model_dump(mode="json")
        for part in path.split("."):
            if not isinstance(current, dict) or part not in current:
                raise KeyError(ref)
            current = current[part]
        if current is None:
            raise KeyError(ref)
        return current

    def _compact_line(self, card: CardProduct) -> str:
        data = card.model_dump(mode="json")
        waiver = data.get("annual_fee_waiver")
        waiver_text = "none"
        if isinstance(waiver, dict):
            waiver_text = _money_text(waiver.get("spend_threshold")) + "/year"
        rewards = data.get("rewards")
        reward_bits: list[str] = []
        if isinstance(rewards, list):
            for rule in rewards:
                if not isinstance(rule, dict):
                    continue
                unit = "points per ₹100" if rule.get("unit") == "points_per_100" else "%"
                rate = rule.get("rate")
                if isinstance(rate, float) and rate == int(rate):
                    rate = int(rate)
                reward_bits.append(f"{rule.get('category')} {rate} {unit}")
        reward_text = "; ".join(reward_bits) if reward_bits else "not published"
        lounge = data.get("lounge_access")
        if isinstance(lounge, dict):
            lounge_text = (
                f"domestic {lounge.get('domestic_per_year')}/year, "
                f"international {lounge.get('international_per_year')}/year"
            )
        else:
            lounge_text = "not published"
        eligibility = data.get("eligibility")
        age = "not published"
        if isinstance(eligibility, dict):
            age = f"{eligibility.get('min_age')}-{eligibility.get('max_age')}"
        return (
            f"{card.id} | {card.name} | {card.tier.value} | "
            f"joining {_money_text(data.get('joining_fee'))} | "
            f"annual {_money_text(data.get('annual_fee'))} | waiver {waiver_text} | "
            f"interest {_pct_text(data.get('interest_rate_monthly_pct'))} monthly, "
            f"{_pct_text(data.get('interest_rate_annual_pct'))} annual | "
            f"forex {_pct_text(data.get('forex_markup_pct'))} | "
            f"rewards {reward_text} | lounge {lounge_text} | age {age}"
        )


def load_catalog(path: Path | str | None = None) -> Catalog:
    catalog_path = Path(path) if path is not None else default_catalog_path()
    raw = json.loads(catalog_path.read_text(encoding="utf-8"))
    rows = raw["cards"] if isinstance(raw, dict) else raw
    if not isinstance(rows, list):
        raise ValueError(f"{catalog_path} does not contain a list of cards")
    cards = [CardProduct.model_validate(row) for row in rows]
    return Catalog(cards)
