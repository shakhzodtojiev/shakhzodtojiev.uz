#!/usr/bin/env bash
# Sends the latest commit to the server and starts it. Run it on your computer:
#   ./ops/deploy.sh my-server
set -euo pipefail

host=${1:?Give the server name, for example: ./ops/deploy.sh my-server}
cd "$(dirname "$0")/.."

if [ -n "$(git status --porcelain)" ]; then
  echo "There are uncommitted changes, they won't be sent to the server."
fi

echo "== Sending the code: $(git log -1 --format='%h %s')"
git archive --format=tar HEAD | ssh "$host" '
  set -e
  sudo mkdir -p /var/www/shakhzodtojiev.uz
  sudo chown "$(id -un):" /var/www/shakhzodtojiev.uz
  rm -rf /var/www/shakhzodtojiev.uz/src
  mkdir /var/www/shakhzodtojiev.uz/src
  tar -x -C /var/www/shakhzodtojiev.uz/src
'
ssh "$host" 'bash /var/www/shakhzodtojiev.uz/src/ops/server.sh'
