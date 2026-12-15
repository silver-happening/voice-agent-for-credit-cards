"""Rules and safe exits for Dhwani.

Each rule names the safe exit to use when it comes up (``exit``, an id from
``safe_exits``). A rule with no exit, such as saying she is an AI, is its own
instruction. The prompt shows each rule with its exit so the note in front of
her matches the file the checks will read.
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
    """Each rule followed by the safe exit to use when it comes up."""
    data = load_compliance(path)
    exits = {entry["id"]: entry["text"] for entry in _entries(data, "safe_exits")}
    lines: list[str] = []
    for rule in _entries(data, "rules"):
        lines.append(f"- {rule['text']}")
        exit_id = rule.get("exit")
        if exit_id:
            if exit_id not in exits:
                raise ValueError(f"rule {rule['id']} names an unknown exit {exit_id}")
            lines.append(f"  Safe exit: {exits[exit_id]}")
    return (
        "Rules, each with the safe exit to use when it comes up. If a rule would be "
        "broken, do not break it: say the safe exit instead.\n" + "\n".join(lines) + "\n\n"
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
        if key == "safe_exits" and ("exit" in item or "safe_exit" in item):
            raise ValueError(f"{key} entry {entry_id} must not name an exit")
        if entry_id in seen:
            raise ValueError(f"duplicate {key} id {entry_id}")
        seen.add(entry_id)
        entry = {"id": entry_id, "text": text.strip()}
        exit_id = item.get("exit")
        if key == "rules" and exit_id is not None:
            if not isinstance(exit_id, str) or not exit_id.strip():
                raise ValueError(f"{key} entry {entry_id} has an empty exit")
            entry["exit"] = exit_id.strip()
        entries.append(entry)
    return entries
