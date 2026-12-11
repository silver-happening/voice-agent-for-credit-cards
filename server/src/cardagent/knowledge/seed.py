"""Validate seed profiles and upsert them when Postgres is up.

``make seed`` always checks ``customers.json`` against its schema and the
catalog ids. Fixture notes (``blurb``, ``asked_live``, ``expected_*``) are
dropped before a session profile is built. Unit tests call ``validate_seed``
and do not need a database.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import yaml
from jsonschema import Draft202012Validator
from jsonschema.protocols import Validator
from pydantic import ValidationError

from cardagent.contracts.customer_profile_schema import CustomerProfile
from cardagent.knowledge.catalog import load_catalog, repo_root

_ASSERTION_KEYS = frozenset({"blurb", "asked_live", "expected_outcome", "expected_top_card_id"})


def seed_dir() -> Path:
    return repo_root() / "data" / "seed"


def customers_path() -> Path:
    override = os.environ.get("PERSONAS_PATH")
    if override:
        return Path(override)
    return seed_dir() / "customers.json"


def database_url() -> str:
    return os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://app:app@localhost:5432/cardagent",
    )


def _validator(schema_path: Path) -> Validator:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def _stable_customer_id(persona_id: str) -> str:
    digest = hashlib.sha256(persona_id.encode("utf-8")).hexdigest()
    return f"{digest[0:8]}-{digest[8:12]}-7{digest[13:16]}-8{digest[17:20]}-{digest[20:32]}"


def session_profile(row: dict[str, Any], *, updated_at: datetime | None = None) -> CustomerProfile:
    """Build the record the call loads. Assertion fields are not copied."""
    profile = row.get("profile")
    if not isinstance(profile, dict):
        profile = {}
    stamp = updated_at if updated_at is not None else datetime.now(UTC)
    payload: dict[str, Any] = {
        "customer_id": _stable_customer_id(str(row["persona_id"])),
        "source": row["source"],
        "holds_hdfc_card": row["holds_hdfc_card"],
        "updated_at": stamp.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    display_name = row.get("display_name")
    if isinstance(display_name, str) and display_name:
        payload["display_name"] = display_name
    offer = row.get("offer")
    if isinstance(offer, dict):
        payload["offer"] = offer
    open_case = row.get("open_case")
    if isinstance(open_case, dict):
        payload["open_case"] = open_case
    for key, value in profile.items():
        if value is None:
            continue
        payload[key] = value
    for key in _ASSERTION_KEYS:
        payload.pop(key, None)
    return CustomerProfile.model_validate(payload)


def validate_seed(
    customers_file: Path | None = None,
    *,
    catalog_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Validate the personas file. Raises ``ValueError`` when a row is bad."""
    path = customers_file if customers_file is not None else customers_path()
    schema_path = seed_dir() / "customers.schema.json"
    validator = _validator(schema_path)
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError(f"{path} must be a list of profiles")
    errors = sorted(validator.iter_errors(rows), key=lambda err: list(err.absolute_path))
    if errors:
        first = errors[0]
        where = "/".join(str(part) for part in first.absolute_path) or "<root>"
        raise ValueError(f"{path} failed schema at {where}: {first.message}")

    catalog = load_catalog(catalog_path)
    typed_rows = cast(list[dict[str, Any]], rows)
    for index, row in enumerate(typed_rows):
        for key in ("offer",):
            offer = row.get(key)
            if isinstance(offer, dict):
                card_id = str(offer.get("card_id", ""))
                if card_id not in catalog.ids():
                    raise ValueError(f"Row {index} offer card_id is not in the catalog: {card_id}")
        expected = row.get("expected_top_card_id")
        if isinstance(expected, str) and expected not in catalog.ids():
            raise ValueError(f"Row {index} expected_top_card_id is not in the catalog: {expected}")
        try:
            session_profile(row)
        except ValidationError as exc:
            persona = row.get("persona_id")
            raise ValueError(f"Row {index} ({persona}) is not a session profile") from exc
    return typed_rows


def _asyncpg_dsn(url: str) -> str:
    if url.startswith("postgresql+asyncpg://"):
        return "postgresql://" + url[len("postgresql+asyncpg://") :]
    return url


async def upsert_profiles(rows: list[dict[str, Any]], url: str) -> int:
    import asyncpg

    connection = await asyncpg.connect(_asyncpg_dsn(url), timeout=2)
    try:
        await connection.execute(
            """
            CREATE TABLE IF NOT EXISTS seed_session_profiles (
                persona_id text PRIMARY KEY,
                session_profile jsonb NOT NULL,
                prior_summaries jsonb NOT NULL,
                loaded_at timestamptz NOT NULL DEFAULT now()
            )
            """
        )
        for row in rows:
            profile = session_profile(row)
            prior = row.get("prior_summaries") or []
            await connection.execute(
                """
                INSERT INTO seed_session_profiles (persona_id, session_profile, prior_summaries)
                VALUES ($1, $2::jsonb, $3::jsonb)
                ON CONFLICT (persona_id) DO UPDATE
                SET session_profile = EXCLUDED.session_profile,
                    prior_summaries = EXCLUDED.prior_summaries,
                    loaded_at = now()
                """,
                str(row["persona_id"]),
                profile.model_dump_json(),
                json.dumps(prior),
            )
    finally:
        await connection.close()
    return len(rows)


def load_objections(path: Path | None = None) -> list[dict[str, Any]]:
    objection_path = path if path is not None else repo_root() / "data" / "kb" / "objections.yaml"
    raw = yaml.safe_load(objection_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("objections.yaml must be a list")
    return cast(list[dict[str, Any]], raw)


def main() -> None:
    rows = validate_seed()
    print(f"validated {len(rows)} profiles in {customers_path()}")
    try:
        loaded = asyncio.run(upsert_profiles(rows, database_url()))
    except Exception as exc:
        print(f"database not reachable, skipped upsert ({type(exc).__name__})")
        return
    print(f"upserted {loaded} session profiles")


if __name__ == "__main__":
    main()
