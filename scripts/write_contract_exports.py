"""Rewrite the contracts package exports after datamodel-codegen."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "contracts" / "schemas"
OUT = ROOT / "server" / "src" / "cardagent" / "contracts" / "__init__.py"


def main() -> None:
    names: list[tuple[str, str]] = []
    for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
        schema = json.loads(path.read_text(encoding="utf-8"))
        title = schema["title"]
        module = path.name.removesuffix(".schema.json").replace("-", "_") + "_schema"
        names.append((module, title))

    lines = [
        '"""Generated pydantic models for the shared contracts.',
        "",
        "Regenerate with ``make contracts``. Do not edit by hand.",
        '"""',
        "",
    ]
    for module, title in names:
        lines.append(f"from .{module} import {title} as {title}")
    lines.append("")
    lines.append("__all__ = [")
    for _, title in names:
        lines.append(f'    "{title}",')
    lines.append("]")
    lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
