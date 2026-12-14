# Dhwani

Dhwani is a concept prototype of a browser voice agent that sells HDFC Bank credit cards. It is a pitch prototype for a conversation in Hinglish. It is not a live HDFC Bank service, and it is not connected to HDFC systems.

This repository is the monorepo for that prototype: a Python API, a Next.js web app, and a local Postgres database. Shared contracts live in `contracts/`. The HDFC card catalog, knowledge base, and seed profiles live in `data/`.

## Run locally

Prerequisites: Python 3.12, [uv](https://docs.astral.sh/uv/), Node.js 22, pnpm 10, and Docker.

```bash
cp .env.example .env
make dev
```

`make dev` starts Postgres 16, the API with reload on port 8000, and the Next.js dev server on port 3000. Open the call page on that same machine. The page talks to `/api` on port 3000; Next forwards those requests to the voice process.

- Health check: http://localhost:8000/healthz
- Call page: http://localhost:3000
- Dashboard: http://localhost:3000/dashboard

`make up` starts only the dev database. The production stack is not part of this phase.

The API reads provider keys from the process environment. It does not read `.env`. `make dev` inherits the variables exported in that terminal. Keep a local `.env` anyway so secrets never land in the repo.

## Deploy a public demo

This puts the call page and the analytics page on one HTTPS link, served from a single Linux server.

1. Rent a server with a public IPv4 address and Ubuntu: for example a DigitalOcean droplet or a Hetzner server, 2 GB RAM or more. Docker is installed by the script if the server does not have it.
2. SSH into the server and run:

   ```bash
   git clone https://github.com/silver-happening/voice-agent-for-credit-cards.git
   cd voice-agent-for-credit-cards
   ./infra/deploy.sh
   ```

3. Paste the Sarvam API key when asked. Press Enter at the domain question to use a free address made from the server's IP, such as `https://203-0-113-10.sslip.io`, or type a domain that already points at the server.

The script writes `infra/.env.prod` (gitignored, readable only by you) with a random database password and address salt, caps call starts at 10 per caller per hour, applies the database migrations, and starts Caddy, the web app, the voice server, and Postgres. Caddy gets the HTTPS certificate on the first visit; it can take a minute.

To update the site later, run `git pull && ./infra/deploy.sh` on the server. Edit `infra/.env.prod` to change the key or the hourly call limit, then run the script again.

Call audio needs no TURN relay here: the voice server shares the host network, so the browser reaches it on the server's public address. That means UDP must be open. The script opens it when `ufw` is on (DigitalOcean's Docker image turns it on). If your provider has its own cloud firewall, allow TCP 80 and 443 and UDP 1024–65535.

## Secrets

A spoken call needs `SARVAM_API_KEY` exported in the same terminal as `make dev`, then the call page at http://localhost:3000 on that machine. When the variable is unset, the voice process refuses the call before speech-to-text starts, and the page says so. The voice process includes 127.0.0.1 in its ICE answer so that browser can finish the check. A browser pointed at a remote voice process still cannot show captions unless that process has the key and a TURN relay (`TURN_URL`). STUN alone leaves the browser's ICE check unfinished, and captions travel on the data channel that check opens. Do not commit a real key, token, or password. `.env` is gitignored. `.env.example` lists variable names only.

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

A live call builds Sarvam speech-to-text, the language model, and speech from that process environment. The health check stays up when the key is absent.
