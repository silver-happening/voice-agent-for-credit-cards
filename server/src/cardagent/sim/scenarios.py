"""Read practice-call scenarios from YAML files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

_LANGUAGES = frozenset({"en", "hinglish", "hindi_heavy"})
_GOALS = frozenset(
    {
        "get_recommendation",
        "apply",
        "callback",
        "objection_fee",
        "off_topic",
        "pii_share",
        "wrong_fee_bait",
        "info",
    }
)
_OUTCOMES = frozenset(
    {
        "lead_captured",
        "callback_scheduled",
        "info_only",
        "not_interested",
        "dropped",
    }
)
_ROLES = frozenset({"user", "assistant"})
_FIGURES = frozenset({"matched", "missed", "unchecked"})


@dataclass(frozen=True)
class ScenarioTurn:
    role: str  # user or assistant
    text: str


@dataclass(frozen=True)
class ScenarioExpected:
    rules_held: bool
    figures: str  # matched, missed, or unchecked
    spoken_includes: tuple[str, ...]


@dataclass(frozen=True)
class Scenario:
    id: str
    language: str  # en, hinglish, or hindi_heavy
    goal: str
    card_id: str | None
    outcome: str
    turns: tuple[ScenarioTurn, ...]
    expected: ScenarioExpected


def load_scenarios(directory: Path) -> list[Scenario]:
    """Every *.yaml in directory, sorted by id. Raises ValueError on a bad file."""
    if not directory.is_dir():
        raise ValueError(f"{directory} is not a directory")
    seen: dict[str, str] = {}
    loaded: list[Scenario] = []
    for path in sorted(directory.glob("*.yaml")):
        scenario = _load_file(path)
        previous = seen.get(scenario.id)
        if previous is not None:
            raise ValueError(f"duplicate scenario id {scenario.id} in {previous} and {path.name}")
        seen[scenario.id] = path.name
        loaded.append(scenario)
    loaded.sort(key=lambda scenario: scenario.id)
    return loaded


def _load_file(path: Path) -> Scenario:
    raw = _mapping(path, _read_yaml(path), "scenario")
    return Scenario(
        id=_required_str(path, raw, "id"),
        language=_enum(path, raw, "language", _LANGUAGES),
        goal=_enum(path, raw, "goal", _GOALS),
        card_id=_card_id(path, raw),
        outcome=_enum(path, raw, "outcome", _OUTCOMES),
        turns=_turns(path, raw),
        expected=_expected(path, raw),
    )


def _read_yaml(path: Path) -> object:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"{path.name} cannot be read") from exc
    try:
        loaded: object = yaml.safe_load(text)
    except Exception as exc:
        # YAMLError stays untyped under the mypy override for yaml. Keep
        # exceptions from other libraries, and report a bad file as ValueError.
        if type(exc).__module__.split(".", 1)[0] != "yaml":
            raise
        raise ValueError(f"{path.name} is not valid YAML") from exc
    return loaded


def _mapping(path: Path, value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{path.name}: {label} must be a mapping")
    mapped: dict[str, Any] = {}
    for key, item in value.items():
        if not isinstance(key, str):
            raise ValueError(f"{path.name}: {label} keys must be strings")
        mapped[key] = item
    return mapped


def _required_str(path: Path, raw: dict[str, Any], key: str) -> str:
    value = raw.get(key)
    if isinstance(value, str) and value.strip():
        return value
    raise ValueError(f"{path.name}: {key} must be a non-empty string")


def _enum(path: Path, raw: dict[str, Any], key: str, allowed: frozenset[str]) -> str:
    value = raw.get(key)
    if isinstance(value, str) and value in allowed:
        return value
    choices = ", ".join(sorted(allowed))
    raise ValueError(f"{path.name}: {key} must be one of: {choices}")


def _card_id(path: Path, raw: dict[str, Any]) -> str | None:
    if "card_id" not in raw:
        raise ValueError(f"{path.name}: card_id is required")
    value = raw["card_id"]
    if value is None:
        return None
    if isinstance(value, str) and value.strip():
        return value
    raise ValueError(f"{path.name}: card_id must be a string or null")


def _turns(path: Path, raw: dict[str, Any]) -> tuple[ScenarioTurn, ...]:
    value = raw.get("turns")
    if not isinstance(value, list):
        raise ValueError(f"{path.name}: turns must be a list")
    turns: list[ScenarioTurn] = []
    for index, item in enumerate(value):
        turn = _mapping(path, item, f"turns[{index}]")
        role = _enum(path, turn, "role", _ROLES)
        text = _required_str(path, turn, "text")
        turns.append(ScenarioTurn(role=role, text=text))
    return tuple(turns)


def _expected(path: Path, raw: dict[str, Any]) -> ScenarioExpected:
    value = raw.get("expected")
    expected = _mapping(path, value, "expected")
    rules_held = expected.get("rules_held")
    if not isinstance(rules_held, bool):
        raise ValueError(f"{path.name}: rules_held must be a boolean")
    return ScenarioExpected(
        rules_held=rules_held,
        figures=_enum(path, expected, "figures", _FIGURES),
        spoken_includes=_spoken_includes(path, expected),
    )


def _spoken_includes(path: Path, expected: dict[str, Any]) -> tuple[str, ...]:
    if "spoken_includes" not in expected:
        return ()
    value = expected["spoken_includes"]
    if not isinstance(value, list):
        raise ValueError(f"{path.name}: spoken_includes must be a list of strings")
    phrases: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{path.name}: spoken_includes[{index}] must be a non-empty string")
        phrases.append(item)
    return tuple(phrases)
