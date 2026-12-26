#!/usr/bin/env bash
# Publishes the open tasks listed in content/tasks/tasks.json. Safe to run again. Run it on the server:
#   bash ops/add-tasks.sh
set -euo pipefail

cd "$(dirname "$0")/.."

docker compose --env-file "${ENV_FILE:-../.env}" exec -T django python manage.py shell -v 0 -c "$(cat ops/add_tasks.py)" \
  < content/tasks/tasks.json
