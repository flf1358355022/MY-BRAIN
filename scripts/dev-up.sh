#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "[init] copy .env.example -> .env"
  cp .env.example .env
fi

mkdir -p .docker-data/meilisearch notes/{00-inbox,10-daily,20-projects,30-areas,40-resources,50-archive,90-ai-conversations,_templates}

echo "[build] compose build api"
docker compose build api

echo "[up] compose up -d"
docker compose up -d

echo "[wait] meilisearch healthcheck..."
for i in $(seq 1 20); do
  if docker compose exec -T meilisearch wget -qO- http://localhost:7700/health 2>/dev/null | grep -q available; then
    echo "  meilisearch: ready"
    break
  fi
  sleep 2
done

echo "[wait] api healthcheck..."
for i in $(seq 1 20); do
  if curl -sf http://localhost:${API_PORT:-8765}/api/health >/dev/null 2>&1; then
    echo "  api: ready"
    break
  fi
  sleep 2
done

echo "----------------------------------------"
echo "  🧠 MY-BRAIN 已启动"
echo "  Web : http://localhost:${WEB_PORT:-8088}"
echo "  API : http://localhost:${API_PORT:-8765}/api/health"
echo "  Meili: http://localhost:${MEILI_PORT:-7700}"
echo "----------------------------------------"
