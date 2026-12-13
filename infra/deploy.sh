#!/usr/bin/env bash
# One-command Dhwani deploy for a Linux server with a public IP address
# (for example a DigitalOcean droplet or a Hetzner server running Ubuntu).
#
#   git clone https://github.com/silver-happening/voice-agent-for-credit-cards.git
#   cd voice-agent-for-credit-cards
#   ./infra/deploy.sh
#
# The first run asks for the Sarvam API key, writes infra/.env.prod, and
# starts Caddy (HTTPS), the web app, the voice server, and Postgres.
# Run it again after `git pull` to rebuild with the new code; it keeps
# infra/.env.prod. Delete that file to start the questions again.
#
# Optional variables that skip a question:
#   SARVAM_API_KEY  the key, instead of typing it
#   DOMAIN          a domain you already pointed at this server

set -euo pipefail

cd "$(dirname "$0")/.."
ENV_FILE=infra/.env.prod
COMPOSE_FILE=infra/docker-compose.prod.yml

say() { printf '\n==> %s\n' "$*"; }

if [ "$(uname -s)" != "Linux" ]; then
  echo "Run this on the Linux server, not on your own computer." >&2
  exit 1
fi

SUDO=""
if [ "$(id -u)" -ne 0 ]; then
  SUDO="sudo"
fi

if ! command -v docker >/dev/null 2>&1; then
  say "Installing Docker"
  curl -fsSL https://get.docker.com | $SUDO sh
fi

DOCKER="docker"
if ! docker info >/dev/null 2>&1; then
  DOCKER="$SUDO docker"
fi
compose() {
  $DOCKER compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" "$@"
}

random_hex() {
  if command -v openssl >/dev/null 2>&1; then
    openssl rand -hex 24
  else
    od -An -N24 -tx1 /dev/urandom | tr -d ' \n'
  fi
}

if [ ! -f "$ENV_FILE" ]; then
  say "Setting up infra/.env.prod"

  public_ip="$(curl -fsS -4 --max-time 10 https://api.ipify.org || true)"
  if [ -z "$public_ip" ]; then
    echo "Could not find this server's public IPv4 address." >&2
    exit 1
  fi

  site="${DOMAIN:-}"
  if [ -z "$site" ]; then
    default_site="$(printf '%s' "$public_ip" | tr '.' '-').sslip.io"
    printf 'Domain for the site (press Enter to use %s): ' "$default_site"
    read -r site
    site="${site:-$default_site}"
  fi

  key="${SARVAM_API_KEY:-}"
  while [ -z "$key" ]; do
    printf 'Sarvam API key (hidden while you type or paste): '
    read -rs key
    echo
  done

  umask 077
  cat >"$ENV_FILE" <<EOF
# Written by infra/deploy.sh. Never commit this file.
SITE_ADDRESS=$site
CORS_ORIGINS=https://$site
SARVAM_API_KEY=$key
POSTGRES_USER=dhwani
POSTGRES_PASSWORD=$(random_hex)
POSTGRES_DB=cardagent
IP_HASH_SALT=$(random_hex)
# Keep strangers from running up the Sarvam bill. Raise these if needed.
MAX_CONCURRENT_CALLS=3
RATE_LIMIT_PER_IP_PER_HOUR=10
EOF
  echo "Saved $ENV_FILE"
fi

# DigitalOcean's Docker image turns on ufw. Open the web ports and the UDP
# ports that call audio uses, or calls connect and stay silent.
if command -v ufw >/dev/null 2>&1 && $SUDO ufw status 2>/dev/null | grep -q "Status: active"; then
  say "Opening firewall ports"
  $SUDO ufw allow 80/tcp >/dev/null
  $SUDO ufw allow 443/tcp >/dev/null
  $SUDO ufw allow 443/udp >/dev/null
  $SUDO ufw allow 1024:65535/udp >/dev/null
fi

say "Building and starting the database"
compose build
compose up -d --wait postgres

say "Applying database migrations"
compose run --rm --no-deps server uv run --no-sync alembic upgrade head

say "Starting the site"
compose up -d --remove-orphans

site="$(grep '^SITE_ADDRESS=' "$ENV_FILE" | cut -d= -f2-)"
say "Dhwani is starting at https://$site"
echo "The HTTPS certificate can take a minute on the first run."
echo "Logs:  docker compose --env-file $ENV_FILE -f $COMPOSE_FILE logs -f"
echo "Stop:  docker compose --env-file $ENV_FILE -f $COMPOSE_FILE down"
