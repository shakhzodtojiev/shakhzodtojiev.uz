#!/usr/bin/env bash
# Publishes an article, and its quiz if it has one, from content/articles. Run it on the server:
#   bash ops/add-article.sh first-open-source-contribution
set -euo pipefail

slug=${1:?Give the name of a folder in content/articles}
cd "$(dirname "$0")/.."

tar -c -C content/articles "$slug" |
  docker compose --env-file "${ENV_FILE:-../.env}" exec -T django python manage.py shell -v 0 -c "$(cat ops/add_article.py)"
