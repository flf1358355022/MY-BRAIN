#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

PORT="${API_PORT:-8765}"
echo "[reindex] POST http://localhost:$PORT/api/reindex"
curl -sf -X POST "http://localhost:$PORT/api/reindex" | python3 -m json.tool
