"""Benefit tags for each card, derived from published figures.

The vocabulary and thresholds live in ``data/catalog/tags.yaml``. A card's
``benefit_tags`` in ``cards.json`` is written from the rules here, never by hand,
so a tag can not disagree with the fee, rate or lounge figure it comes from.

    uv run python -m cardagent.knowledge.tags          # rewrite benefit_tags
    uv run python -m cardagent.knowledge.tags --check  # fail if any card is stale
"""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from cardagent.knowledge.catalog import default_catalog_path, repo_root

_BASE_CATEGORIES = frozenset({"retail spends", "other spends"})
_UNLIMITED_LOUNGE = re.compile(r"unlimited lounge|lounge access is unlimited", re.IGNORECASE)


def tags_path() -> Path:
    return repo_root() / "data" / "catalog" / "tags.yaml"


def load_vocabulary(path: Path | None = None) -> dict[str, dict[str, Any]]:
    """Tag id to its definition, in file order."""
    raw = yaml.safe_load((path or tags_path()).read_text(encoding="utf-8"))
    return dict(raw["tags"])


def _rupees(money: object) -> float | None:
    if not isinstance(money, Mapping):
        return None
    return float(money["amount_minor"]) / 100


def _lounge_visits(card: Mapping[str, Any]) -> int:
    lounge = card.get("lounge_access")
    if not isinstance(lounge, Mapping):
        return 0
    return int(lounge.get("domestic_per_year", 0)) + int(lounge.get("international_per_year", 0))


def _says_unlimited_lounge(card: Mapping[str, Any]) -> bool:
    text = " ".join([*card.get("highlights", []), str(card.get("note") or "")])
    return _UNLIMITED_LOUNGE.search(text) is not None


def _holds(tag: str, params: Mapping[str, Any], card: Mapping[str, Any]) -> bool:
    rewards = card.get("rewards", [])
    cashback = [r["rate"] for r in rewards if r["unit"] == "percent_cashback"]
    if tag == "cashback":
        return bool(cashback)
    if tag == "high_cashback":
        return any(float(rate) >= float(params["min_rate_pct"]) for rate in cashback)
    if tag == "reward_points":
        return any(r["unit"] == "points_per_100" for r in rewards)
    if tag == "high_reward_points":
        base = [
            r["rate"]
            for r in rewards
            if r["unit"] == "points_per_100" and r["category"] in _BASE_CATEGORIES
        ]
        return any(float(rate) >= float(params["min_points_per_100"]) for rate in base)
    if tag == "low_interest":
        monthly = card.get("interest_rate_monthly_pct")
        return monthly is not None and monthly <= params["max_monthly_pct"]
    if tag == "airport_lounge":
        return _lounge_visits(card) > 0 or _says_unlimited_lounge(card)
    if tag == "low_annual_fee":
        fee = _rupees(card.get("annual_fee"))
        return fee is not None and fee <= params["max_annual_fee_inr"]
    if tag == "easy_fee_waiver":
        waiver = card.get("annual_fee_waiver")
        spend = _rupees(waiver.get("spend_threshold")) if isinstance(waiver, Mapping) else None
        return spend is not None and spend <= params["max_waiver_spend_inr"]
    if tag == "low_forex":
        forex = card.get("forex_markup_pct")
        return forex is not None and forex <= params["max_forex_pct"]
    if tag == "premium":
        return bool(card["tier"] == "premium")
    if tag == "entry_level":
        return bool(card["tier"] == "entry")
    raise KeyError(f"tags.yaml has a derived tag with no rule in tags.py: {tag}")


def derive_tags(
    card: Mapping[str, Any],
    vocabulary: Mapping[str, Mapping[str, Any]] | None = None,
) -> list[str]:
    """Tags for one card record (a ``cards.json`` entry), in vocabulary order."""
    vocab = vocabulary if vocabulary is not None else load_vocabulary()
    segments = {str(item) for item in card.get("target_segments", [])}
    found: list[str] = []
    for tag, spec in vocab.items():
        if spec["kind"] == "spend":
            hit = tag in segments
        else:
            hit = _holds(tag, spec.get("params", {}), card)
        if hit:
            found.append(tag)
    return found


def unknown_segments(
    card: Mapping[str, Any], vocabulary: Mapping[str, Mapping[str, Any]] | None = None
) -> set[str]:
    """Target segments that have no spend tag, so a card can not be matched on them."""
    vocab = vocabulary if vocabulary is not None else load_vocabulary()
    spend = {tag for tag, spec in vocab.items() if spec["kind"] == "spend"}
    return {str(item) for item in card.get("target_segments", [])} - spend


def _line_for(tags: list[str]) -> str:
    return '      "benefit_tags": ' + json.dumps(tags) + ","


def rewrite(path: Path | None = None, *, write: bool = True) -> list[str]:
    """Set ``benefit_tags`` on every card. Returns ids of cards that changed."""
    target = path or default_catalog_path()
    text = target.read_text(encoding="utf-8")
    vocab = load_vocabulary()
    cards = {card["id"]: card for card in json.loads(text)["cards"]}
    out: list[str] = []
    changed: list[str] = []
    current: str | None = None
    for line in text.splitlines():
        match = re.match(r'^      "id": "([^"]+)",$', line)
        if match:
            current = match.group(1)
        if line.startswith('      "benefit_tags":'):
            # Replaced where target_segments is written, so a stale line is dropped here.
            continue
        out.append(line)
        if line.startswith('      "target_segments":') and current is not None:
            wanted = derive_tags(cards[current], vocab)
            out.append(_line_for(wanted))
            if cards[current].get("benefit_tags") != wanted:
                changed.append(current)
    if write and changed:
        target.write_text("\n".join(out) + "\n", encoding="utf-8")
    return changed


def main(argv: list[str]) -> int:
    check = "--check" in argv
    changed = rewrite(write=not check)
    if check and changed:
        print("benefit_tags are stale for: " + ", ".join(changed), file=sys.stderr)
        return 1
    print(("stale: " if check else "updated: ") + (", ".join(changed) or "none"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
