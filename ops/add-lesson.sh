#!/usr/bin/env bash
# Publishes a lesson and its quiz from content/lessons. Run it on the server:
#   bash ops/add-lesson.sh build-your-own-docker-image
set -euo pipefail

slug=${1:?Give the name of a folder in content/lessons}
cd "$(dirname "$0")/.."

tar -c -C content/lessons "$slug" |
  docker compose --env-file "${ENV_FILE:-../.env}" exec -T django python manage.py shell -v 0 -c "$(cat ops/add_lesson.py)"
