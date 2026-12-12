"""Turn knowledge files into contract KBChunk objects.

FAQ and policy chunks keep the ids from ``kb.py``. Objection chunks are one
entry each from ``objections.yaml``. This module does not embed or search.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from cardagent.contracts.kb_chunk_schema import KBChunk
from cardagent.knowledge.catalog import repo_root
from cardagent.knowledge.kb import KbSection, kb_root, load_kb_sections
from cardagent.knowledge.seed import load_objections

_CARD_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def load_chunks(root: Path | None = None) -> list[KBChunk]:
    """Load FAQ, policy, and objection chunks.

    ``root`` defaults to the repo ``data/kb`` directory, the same root
    ``load_kb_sections`` uses. Duplicate ids are an error.
    """
    base = root if root is not None else kb_root()
    chunks = [_chunk_from_section(section) for section in load_kb_sections(base)]
    chunks.extend(_objection_chunks(base / "objections.yaml"))
    _require_unique(chunks)
    return chunks


def _chunk_from_section(section: KbSection) -> KBChunk:
    return KBChunk.model_validate(
        {
            "id": section.chunk_id,
            "text": section.body,
            "type": section.kind,
            "topic": section.topic,
            "card_ids": list(section.card_ids),
            "source_path": section.source_path,
            "title": section.title,
        }
    )


def _objection_chunks(path: Path) -> list[KBChunk]:
    source_path = _source_path(path)
    chunks: list[KBChunk] = []
    for row in load_objections(path):
        chunk_id = _required_str(row, "id")
        chunks.append(
            KBChunk.model_validate(
                {
                    "id": chunk_id,
                    "text": _objection_text(row, chunk_id),
                    "type": "objection",
                    "topic": "objection",
                    "card_ids": _card_ids(row.get("facts_to_cite"), chunk_id),
                    "source_path": source_path,
                    "title": _title_from_id(chunk_id),
                }
            )
        )
    return chunks


def _objection_text(row: dict[str, Any], chunk_id: str) -> str:
    triggers = row.get("triggers")
    if not isinstance(triggers, list) or not triggers:
        raise ValueError(f"{chunk_id} is missing triggers")
    lines = ["Triggers:"]
    for trigger in triggers:
        if not isinstance(trigger, str) or not trigger.strip():
            raise ValueError(f"{chunk_id} has an empty trigger")
        lines.append(trigger.strip())
    lines.append(f"Acknowledge: {_required_str(row, 'acknowledge')}")
    lines.append(f"Reframe: {_required_str(row, 'reframe')}")
    lines.append(f"Next step: {_required_str(row, 'next_step')}")
    return "\n".join(lines)


def _card_ids(facts: object, chunk_id: str) -> list[str]:
    if not isinstance(facts, list):
        raise ValueError(f"{chunk_id} facts_to_cite must be a list")
    found: list[str] = []
    for fact in facts:
        if not isinstance(fact, str) or not fact.strip():
            raise ValueError(f"{chunk_id} facts_to_cite entries must be strings")
        slug = fact.split(".", 1)[0]
        if not _CARD_ID.fullmatch(slug):
            raise ValueError(f"{chunk_id} fact {fact!r} has no card id")
        if slug not in found:
            found.append(slug)
    return found


def _title_from_id(chunk_id: str) -> str:
    words = [word for word in chunk_id.split("-") if word]
    if not words:
        raise ValueError(f"objection id {chunk_id!r} has no title")
    return " ".join([words[0].capitalize(), *words[1:]])


def _required_str(row: dict[str, Any], key: str) -> str:
    value = row.get(key)
    if not isinstance(value, str):
        raise ValueError(f"objection is missing {key}")
    text = " ".join(value.split())
    if not text:
        raise ValueError(f"objection is missing {key}")
    return text


def _source_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(repo_root()).as_posix()
    except ValueError:
        return path.as_posix()


def _require_unique(chunks: list[KBChunk]) -> None:
    seen: set[str] = set()
    for chunk in chunks:
        if chunk.id in seen:
            raise ValueError(f"Duplicate knowledge chunk id: {chunk.id}")
        seen.add(chunk.id)
