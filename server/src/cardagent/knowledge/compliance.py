"""Rules and safe exits for Dhwani.

The two lists are separate. A rule does not name a safe exit. The prompt
shows both so the note in front of her matches the file the checks will read.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from cardagent.knowledge.catalog import repo_root


def compliance_path() -> Path:
    return repo_root() / "data" / "catalog" / "compliance.yaml"


def load_compliance(path: Path | None = None) -> dict[str, Any]:
    raw = yaml.safe_load((path or compliance_path()).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("compliance file is not a mapping")
    return raw


def rules_and_exits_prompt(path: Path | None = None) -> str:
    """The two lists, with no link from a rule to an exit."""
    data = load_compliance(path)
    rules = _entries(data, "rules")
    exits = _entries(data, "safe_exits")
    rule_lines = "\n".join(f"- {entry['text']}" for entry in rules)
    exit_lines = "\n".join(f"- {entry['text']}" for entry in exits)
    return (
        "Rules:\n"
        f"{rule_lines}\n\n"
        "Safe exits. These are not tied to a single rule. Use the one that fits:\n"
        f"{exit_lines}\n\n"
    )


def _entries(data: dict[str, Any], key: str) -> list[dict[str, str]]:
    raw = data.get(key)
    if not isinstance(raw, list) or not raw:
        raise ValueError(f"compliance file is missing {key}")
    entries: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError(f"{key} entry is not a mapping")
        entry_id = item.get("id")
        text = item.get("text")
        if not isinstance(entry_id, str) or not entry_id.strip():
            raise ValueError(f"{key} entry is missing an id")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{key} entry {entry_id} is missing text")
        if "exit" in item or "safe_exit" in item:
            raise ValueError(f"{key} entry {entry_id} must not name an exit")
        if entry_id in seen:
            raise ValueError(f"duplicate {key} id {entry_id}")
        seen.add(entry_id)
        entries.append({"id": entry_id, "text": text.strip()})
    return entries
