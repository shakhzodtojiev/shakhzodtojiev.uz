#!/usr/bin/env bash
# Oxirgi commitni serverga yuboradi va ishga tushiradi. Kompyuterda ishlatiladi:
#   ./ops/deploy.sh my-server
set -euo pipefail

host=${1:?Server nomini yozing, masalan: ./ops/deploy.sh my-server}
cd "$(dirname "$0")/.."

if [ -n "$(git status --porcelain)" ]; then
  echo "Commit qilinmagan o'zgarishlar bor, ular serverga ketmaydi."
fi

echo "== Kod yuborilyapti: $(git log -1 --format='%h %s')"
git archive --format=tar HEAD | ssh "$host" '
  set -e
  sudo mkdir -p /var/www/shakhzodtojiev.uz
  sudo chown "$(id -un):" /var/www/shakhzodtojiev.uz
  rm -rf /var/www/shakhzodtojiev.uz/src
  mkdir /var/www/shakhzodtojiev.uz/src
  tar -x -C /var/www/shakhzodtojiev.uz/src
'
ssh "$host" 'bash /var/www/shakhzodtojiev.uz/src/ops/server.sh'
