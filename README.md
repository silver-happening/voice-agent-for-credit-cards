# Dhwani

Dhwani is a concept prototype of a browser voice agent that sells HDFC Bank credit cards. It is a pitch prototype for a conversation in Hinglish. It is not a live HDFC Bank service, and it is not connected to HDFC systems.

This repository is the monorepo for that prototype: a Python API, a Next.js web app, and a local Postgres database. Shared contracts live in `contracts/`. The HDFC card catalog, knowledge base, and seed profiles live in `data/`.

## Run locally

Prerequisites: Python 3.12, [uv](https://docs.astral.sh/uv/), Node.js 22, pnpm 10, and Docker.

```bash
cp .env.example .env
make dev
```

`make dev` starts Postgres 16, the API with reload on port 8000, and the Next.js dev server on port 3000.

- Health check: http://localhost:8000/healthz
- Call page placeholder: http://localhost:3000
- Dashboard placeholder: http://localhost:3000/dashboard

`make up` starts only the dev database. The production stack is not part of this phase.

The API does not read `.env` yet. Keep a local `.env` anyway so secrets never land in the repo.

## Secrets

`SARVAM_API_KEY` is required later for speech-to-text, the language model, text-to-speech, and the eval judge. Leave it empty for this skeleton. Do not commit a real key, token, or password. `.env` is gitignored. `.env.example` lists variable names only.

## Checks

```bash
make test
make lint
make typecheck
```

`make test` runs the API tests, including contract example checks, and the web page smoke test. `make lint` runs Ruff, ESLint, and Prettier. `make typecheck` runs mypy (strict) and `tsc`. `make contracts` regenerates the Python and TypeScript types and fails if they drift.

`make seed` validates `data/seed/customers.json` against the catalog and, when Postgres is reachable, upserts the session profiles. `index`, `migrate`, and `eval` still print `not implemented`.

## Contracts

`contracts/schemas/` is JSON Schema draft 2020-12. `contracts/tools.json` is the OpenAI-style tool list. `contracts/events.md` lists call events. `contracts/examples/` has one valid example per schema.

`blurb`, `asked_live`, `expected_outcome`, and `expected_top_card_id` are fixture metadata. They are not fields on `CustomerProfile`.

```bash
make contracts
```

## Voice dependencies

`pipecat-ai` is pinned at 1.18.0 with the extras that release publishes: `webrtc`, `deepgram`, `openai`, `anthropic`, `google`, `groq`, and `sarvam`. `silero`, `cartesia`, and `elevenlabs` are not extras in 1.18.0; those services are in the base package. The separate `pipecat-ai-flows` package is not installed. It is frozen to `pipecat-ai` before 1.5, and 1.18 includes `pipecat.flows` instead.

Nothing in this skeleton calls Sarvam or any other model API.
