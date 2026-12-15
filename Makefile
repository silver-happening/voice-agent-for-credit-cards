# Dhwani development commands.
# `dev` starts Postgres, the API, and the web app.
# `contracts` regenerates Python and TypeScript from contracts/schemas and
# fails if those generated files drift.
# `index` builds the local FAQ search index.
# `eval` plays the practice calls and scores figures and rules. Reply time is not measured.
# migrate applies the Alembic revision in server/migrations.

COMPOSE := docker compose -f infra/docker-compose.dev.yml

.PHONY: dev test lint typecheck contracts index migrate seed eval judge judge-backfill bakeoff up \
	test-server test-web lint-server lint-web typecheck-server typecheck-web \
	server-dev web-dev graphify

dev: up
	@echo "API http://localhost:8000/healthz"
	@echo "Web http://localhost:3000"
	@set -eu; \
	trap 'kill 0' INT TERM EXIT; \
	$(MAKE) server-dev & \
	$(MAKE) web-dev & \
	wait

server-dev:
	cd server && uv run uvicorn cardagent.app:app --host 0.0.0.0 --port 8000 --reload

web-dev:
	cd web && pnpm dev

up:
	$(COMPOSE) up -d --wait

test: test-server test-web

test-server:
	cd server && uv run pytest

test-web:
	cd web && pnpm test

lint: lint-server lint-web

lint-server:
	cd server && uv run ruff check . && uv run ruff format --check .

lint-web:
	cd web && pnpm lint && pnpm format:check

typecheck: typecheck-server typecheck-web

typecheck-server:
	cd server && uv run mypy

typecheck-web:
	cd web && pnpm typecheck

contracts:
	bash scripts/gen_contracts.sh
	git diff --exit-code -- server/src/cardagent/contracts web/lib/contracts
	@untracked="$$(git ls-files --others --exclude-standard -- server/src/cardagent/contracts web/lib/contracts)"; \
	if [ -n "$$untracked" ]; then \
		echo "Untracked generated contract files:"; \
		echo "$$untracked"; \
		exit 1; \
	fi

index:
	cd server && uv run python -m cardagent.knowledge.indexer

eval:
	cd server && uv run python -m cardagent.sim

# LLM judge over the practice scenarios. Needs SARVAM_API_KEY (or JUDGE_API_KEY). Pass ARGS="--only id -v".
judge:
	cd server && uv run python -m cardagent.evals.judge $(ARGS)

# Grade stored calls the judge has not seen. Lists them unless ARGS="--apply".
judge-backfill:
	cd server && uv run python -m cardagent.evals.backfill $(ARGS)

migrate:
	cd server && uv run alembic upgrade head

seed:
	cd server && uv run python -m cardagent.knowledge.seed

bakeoff:
	cd server && uv run python -m cardagent.bakeoff

# Local code-only graph. Installs the graphify CLI when it is missing.
graphify:
	@set -eu; \
	if ! command -v graphify >/dev/null 2>&1; then \
		uv tool install graphifyy; \
		uv tool update-shell >/dev/null 2>&1 || true; \
	fi; \
	if command -v graphify >/dev/null 2>&1; then \
		bin=graphify; \
	else \
		bin="$$(uv tool dir --bin)/graphify"; \
	fi; \
	"$$bin" extract . --code-only; \
	"$$bin" cluster-only . --no-label
