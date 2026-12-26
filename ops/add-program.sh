#!/usr/bin/env bash
# Publishes an open source program and its quiz from content/open-source. Run it on the server:
#   bash ops/add-program.sh nextcloud
set -euo pipefail

slug=${1:?Give the name of a folder in content/open-source}
cd "$(dirname "$0")/.."

tar -c -C content/open-source "$slug" |
  docker compose --env-file "${ENV_FILE:-../.env}" exec -T django python manage.py shell -v 0 -c "$(cat ops/add_program.py)"
