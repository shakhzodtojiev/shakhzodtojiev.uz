#!/usr/bin/env bash
# Serverda ops/deploy.sh ishga tushiradi. Qayta ishlatish xavfsiz.
set -euo pipefail

domain=shakhzodtojiev.uz
cd /var/www/shakhzodtojiev.uz

if [ ! -f .env ]; then
  echo "== Parollar yaratilyapti"
  (
    umask 077
    cat > .env <<ENV
POSTGRES_PASSWORD=$(openssl rand -hex 24)
DJANGO_SECRET_KEY=$(openssl rand -hex 50)
DJANGO_SECURE_COOKIES=1
DJANGO_ALLOWED_HOSTS=$domain
DJANGO_CSRF_TRUSTED_ORIGINS=https://$domain
ENV
  )
fi

echo "== Konteynerlar yig'ilyapti"
(cd src && docker compose --env-file ../.env up -d --build --wait)

# Certbot bu faylga HTTPS qismini qo'shadi, shuning uchun bor bo'lsa almashtirilmaydi.
site=/etc/nginx/sites-enabled/$domain
if [ ! -e "$site" ]; then
  echo "== nginx'ga sayt qo'shilyapti"
  sudo cp src/ops/nginx.conf "$site"
  if ! sudo nginx -t; then
    sudo rm "$site"
    echo "nginx sozlamasi xato chiqdi va olib tashlandi. Boshqa saytlarga ta'siri yo'q." >&2
    exit 1
  fi
  sudo systemctl reload nginx
fi

curl -fsS -o /dev/null -H "Host: $domain" http://127.0.0.1:3100/
echo "== Sayt serverda ishlayapti"

ip=$(hostname -I | awk '{print $1}')
current=$(getent ahostsv4 "$domain" | awk 'NR==1 {print $1}' || true)
if [ "$current" != "$ip" ]; then
  echo
  echo "Domen hali bu serverga qaramaydi. Hozirgi manzili: ${current:-topilmadi}"
  echo "aHOST panelida DNS-xosting, DNS-menejer bo'limini oching va @ nomli A yozuvini shunga almashtiring:"
  echo "  $ip"
  echo "www yozuvi CNAME bo'lib $domain ga qarab tursin, unga tegilmaydi."
  echo "Keyin shu skriptni yana ishga tushiring."
elif ! sudo test -d "/etc/letsencrypt/live/$domain"; then
  echo
  echo "Domen ulangan. HTTPS uchun serverda bitta buyruq qoldi:"
  echo "  sudo certbot --nginx --redirect -d $domain -d www.$domain"
else
  echo "Tayyor: https://$domain"
fi
