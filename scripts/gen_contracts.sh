#!/usr/bin/env bash
# Regenerate pydantic and TypeScript from contracts/schemas.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="${HOME}/.local/bin:${PATH}"

cd "${ROOT}/server"
uv sync --frozen --group dev

uv run datamodel-codegen \
  --input "${ROOT}/contracts/schemas" \
  --input-file-type jsonschema \
  --output "${ROOT}/server/src/cardagent/contracts" \
  --output-model-type pydantic_v2.BaseModel \
  --target-python-version 3.12 \
  --use-schema-description \
  --field-constraints \
  --use-title-as-name \
  --use-double-quotes \
  --reuse-model \
  --collapse-root-models \
  --strict-nullable \
  --disable-timestamp \
  --formatters builtin

uv run python "${ROOT}/scripts/write_contract_exports.py"
uv run ruff format src/cardagent/contracts
uv run ruff check --fix src/cardagent/contracts

cd "${ROOT}/web"
pnpm install --frozen-lockfile
node "${ROOT}/scripts/gen_ts_contracts.mjs"
pnpm exec prettier --write lib/contracts
