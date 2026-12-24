#!/usr/bin/env bash
# Google, Telegram, GitHub va email orqali kirish kalitlarini .env fayliga yozadi. Serverda qo'lda ishga tushiriladi:
#   bash /var/www/shakhzodtojiev.uz/src/ops/kalitlar.sh
# Kerak bo'lmagan savolda Enter bosing: o'sha usul avvalgi holicha qoladi.
set -euo pipefail
cd "${SITE_DIR:-/var/www/shakhzodtojiev.uz}"

changed=
save() {
  # Qiymat .env ichida bir tirnoq (') orasida turadi, shuning uchun unda ' bo'lolmaydi.
  if [[ $2 == *"'"* ]]; then echo "Qiymatda ' belgisi bo'lmasin." >&2; exit 1; fi
  local new
  new=$(mktemp .env.XXXXXX)
  { grep -v "^$1=" .env || true; printf "%s='%s'\n" "$1" "$2"; } > "$new"
  chmod 600 "$new"
  mv "$new" .env
  changed=1
}
ask() { local value; read -rp "$2: " value; printf -v "$1" '%s' "${value//[[:space:]]/}"; }
# Maxfiy qiymat ekranda ko'rinmaydi.
ask_secret() { local value; read -rsp "$2 (ko'rinmaydi): " value; echo; printf -v "$1" '%s' "${value//[[:space:]]/}"; }

pair() {
  local id secret
  ask id "$1 Client ID"
  if [ -z "$id" ]; then echo "  o'tkazib yuborildi"; return; fi
  ask_secret secret "$1 Client Secret"
  if [ -z "$secret" ]; then echo "  Secret kiritilmadi, o'tkazib yuborildi"; return; fi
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
echo "== Email (xat yuboradigan Gmail)"
ask mail "Gmail manzili"
if [ -n "$mail" ]; then
  ask_secret password "16 belgili ilova paroli"
  if [ -n "$password" ]; then
    save EMAIL_HOST smtp.gmail.com
    save EMAIL_PORT 587
    save EMAIL_HOST_USER "$mail"
    save EMAIL_HOST_PASSWORD "$password"
  fi
fi

if [ -z "$changed" ]; then echo "Hech narsa o'zgarmadi."; exit 0; fi
echo
echo "== Sayt yangi kalitlar bilan qayta ishga tushyapti"
(cd src && docker compose --env-file ../.env up -d --wait django)
if [ -n "$mail" ]; then
  echo "== Sinov xati yuborilyapti: $mail"
  (cd src && docker compose --env-file ../.env exec -T django python manage.py sendtestemail "$mail") \
    || echo "Xat ketmadi. Gmail manzili va ilova parolini tekshirib, skriptni yana ishga tushiring." >&2
fi
echo "Tayyor. Ulangan usullar kirish sahifasida ko'rinadi."
