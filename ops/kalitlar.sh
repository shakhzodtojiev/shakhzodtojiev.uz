#!/usr/bin/env bash
# Writes the Google, Telegram, GitHub and email sign-in keys to .env ("kalitlar" is Uzbek for "keys"). Run by hand on the server:
#   bash /var/www/shakhzodtojiev.uz/src/ops/kalitlar.sh
# Press Enter to skip a question: that method stays as it was.
set -euo pipefail
cd "${SITE_DIR:-/var/www/shakhzodtojiev.uz}"

changed=
save() {
  # Values are single-quoted in .env, so they can't contain a '.
  if [[ $2 == *"'"* ]]; then echo "The value can't contain a '." >&2; exit 1; fi
  local new
  new=$(mktemp .env.XXXXXX)
  { grep -v "^$1=" .env || true; printf "%s='%s'\n" "$1" "$2"; } > "$new"
  chmod 600 "$new"
  mv "$new" .env
  changed=1
}
ask() { local value; read -rp "$2: " value; printf -v "$1" '%s' "${value//[[:space:]]/}"; }
# A secret isn't shown on the screen.
ask_secret() { local value; read -rsp "$2 (hidden): " value; echo; printf -v "$1" '%s' "${value//[[:space:]]/}"; }

pair() {
  local id secret
  ask id "$1 Client ID"
  if [ -z "$id" ]; then echo "  skipped"; return; fi
  ask_secret secret "$1 Client Secret"
  if [ -z "$secret" ]; then echo "  No secret entered, skipped"; return; fi
  save "$2_CLIENT_ID" "$id"
  save "$2_CLIENT_SECRET" "$secret"
}

echo "== Google (Google Cloud Console, Google Auth Platform, Clients)"
pair Google GOOGLE
echo
echo "== Telegram (@BotFather, Login Widget)"
pair Telegram TELEGRAM
echo
echo "== GitHub (Settings, Developer settings, OAuth Apps)"
pair GitHub GITHUB
echo
echo "== Email (the Gmail account that sends letters)"
ask mail "Gmail address"
if [ -n "$mail" ]; then
  ask_secret password "16-character app password"
  if [ -n "$password" ]; then
    save EMAIL_HOST smtp.gmail.com
    save EMAIL_PORT 587
    save EMAIL_HOST_USER "$mail"
    save EMAIL_HOST_PASSWORD "$password"
  fi
fi

if [ -z "$changed" ]; then echo "Nothing changed."; exit 0; fi
echo
echo "== Restarting the site with the new keys"
(cd src && docker compose --env-file ../.env up -d --wait django)
if [ -n "$mail" ]; then
  echo "== Sending a test letter: $mail"
  (cd src && docker compose --env-file ../.env exec -T django python manage.py sendtestemail "$mail") \
    || echo "The letter wasn't sent. Check the Gmail address and the app password, then run the script again." >&2
fi
echo "Done. The connected methods now show on the sign-in page."
