"""Read FAQ and policy markdown into stable chunk ids.

This is the document shape the retrieval index will consume later. It does not
embed or search.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

from cardagent.knowledge.catalog import repo_root

Kind = Literal["faq", "policy"]


@dataclass(frozen=True, slots=True)
class KbSection:
    chunk_id: str
    title: str
    body: str
    topic: str
    card_ids: tuple[str, ...]
    source_path: str
    kind: Kind


def kb_root() -> Path:
    return repo_root() / "data" / "kb"


def load_kb_sections(root: Path | None = None) -> list[KbSection]:
    base = root if root is not None else kb_root()
    sections: list[KbSection] = []
    sections.extend(_load_faq_dir(base / "faq"))
    sections.extend(_load_faq_dir(base / "cards"))
    sections.extend(_load_policy_dir(base / "policies"))
    ids = [section.chunk_id for section in sections]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate knowledge chunk id")
    return sections


def _split_front_matter(text: str) -> tuple[dict[str, object], str]:
    if not text.startswith("---\n"):
        raise ValueError("Knowledge file is missing front matter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("Knowledge file front matter is not closed")
    raw = yaml.safe_load(text[4:end])
    if not isinstance(raw, dict):
        raise ValueError("Knowledge front matter is not a mapping")
    body = text[end + len("\n---\n") :]
    return raw, body


def _card_ids(meta: dict[str, object]) -> tuple[str, ...]:
    raw = meta.get("card_ids", [])
    if raw is None:
        return ()
    if not isinstance(raw, list):
        raise ValueError("card_ids must be a list")
    return tuple(str(item) for item in raw)


def _load_faq_dir(path: Path) -> list[KbSection]:
    sections: list[KbSection] = []
    for file_path in sorted(path.glob("*.md")):
        meta, body = _split_front_matter(file_path.read_text(encoding="utf-8"))
        topic = str(meta["topic"])
        card_ids = _card_ids(meta)
        relative = file_path.relative_to(repo_root()).as_posix()
        for title, chunk_id, answer in _faq_blocks(body, file_path.name):
            sections.append(
                KbSection(
                    chunk_id=chunk_id,
                    title=title,
                    body=answer,
                    topic=topic,
                    card_ids=card_ids,
                    source_path=relative,
                    kind="faq",
                )
            )
    return sections


def _faq_blocks(body: str, name: str) -> list[tuple[str, str, str]]:
    chunks = body.split("\n## Q: ")
    if len(chunks) < 2:
        raise ValueError(f"{name} has no ## Q: headings")
    blocks: list[tuple[str, str, str]] = []
    for chunk in chunks[1:]:
        lines = chunk.splitlines()
        title = lines[0].strip()
        chunk_id = ""
        answer_lines: list[str] = []
        for line in lines[1:]:
            if line.startswith("chunk_id:"):
                chunk_id = line.split(":", 1)[1].strip()
            else:
                answer_lines.append(line)
        answer = "\n".join(answer_lines).strip()
        if not title or not chunk_id or not answer:
            raise ValueError(f"{name} has a question without a chunk_id or an answer")
        blocks.append((title, chunk_id, answer))
    return blocks


def _load_policy_dir(path: Path) -> list[KbSection]:
    sections: list[KbSection] = []
    for file_path in sorted(path.glob("*.md")):
        meta, body = _split_front_matter(file_path.read_text(encoding="utf-8"))
        chunk_id = str(meta["chunk_id"])
        title_line, _, rest = body.lstrip().partition("\n")
        if not title_line.startswith("## "):
            raise ValueError(f"{file_path.name} policy is missing a heading")
        title = title_line[3:].strip()
        answer = rest.strip()
        if not answer:
            raise ValueError(f"{file_path.name} policy is empty")
        relative = file_path.relative_to(repo_root()).as_posix()
        sections.append(
            KbSection(
                chunk_id=chunk_id,
                title=title,
                body=answer,
                topic=str(meta["topic"]),
                card_ids=_card_ids(meta),
                source_path=relative,
                kind="policy",
            )
        )
    return sections
