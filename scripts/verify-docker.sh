#!/usr/bin/env bash
set -Eeuo pipefail

# Runs the production stack with an isolated Compose project and disposable
# credentials. The trap removes only this uniquely named project's containers
# and volumes. It never targets the default production project.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT="flowlyra-verify-$$"
COMPOSE=(docker compose --project-name "$PROJECT" -f "$ROOT_DIR/docker/docker-compose.prod.yml")

export POSTGRES_PASSWORD="verify-db-$(date +%s)-$$"
export REDIS_PASSWORD="verify-redis-$(date +%s)-$$"
export SECRET_KEY="verify-only-secret-key-$(date +%s)-$$-not-for-production"
export ENCRYPTION_KEY=""
export API_BASE_URL="http://localhost"
export FRONTEND_BASE_URL="http://localhost"
export CORS_ORIGINS="http://localhost"

cleanup() {
  "${COMPOSE[@]}" down --volumes --remove-orphans || true
}
trap cleanup EXIT INT TERM

cd "$ROOT_DIR"
"${COMPOSE[@]}" config --quiet
"${COMPOSE[@]}" build
"${COMPOSE[@]}" up -d
"${COMPOSE[@]}" ps

backend_id="$("${COMPOSE[@]}" ps -q backend)"
if [[ -z "$backend_id" ]]; then
  echo "Backend container was not created" >&2
  exit 1
fi

ready=0
for _ in $(seq 1 60); do
  if docker exec "$backend_id" curl -fsS http://localhost:8000/health >/dev/null; then
    ready=1
    break
  fi
  sleep 2
done

"${COMPOSE[@]}" logs --no-color --tail=200
if [[ "$ready" -ne 1 ]]; then
  echo "Backend health check did not pass; see logs above (including migration output)." >&2
  exit 1
fi

echo "Isolated production Compose startup, Alembic startup migration, and health check passed."
