#!/usr/bin/env bash
# Serverda ops/deploy.sh ishga tushiradi. Qayta ishlatish xavfsiz.
set -euo pipefail

domain=shakhzodtojiev.uz
site=/etc/nginx/sites-enabled/$domain
cd /var/www/shakhzodtojiev.uz

# Yangi sozlama tekshiruvdan o'tmasa, avvalgisi qaytadi va nginx qayta yuklanmaydi.
install_site() {
  local old
  old=$(mktemp)
  if [ -e "$site" ]; then sudo cat "$site" > "$old"; fi
  sudo tee "$site" < "$1" > /dev/null
  if ! sudo nginx -t; then
    if [ -s "$old" ]; then sudo tee "$site" < "$old" > /dev/null; else sudo rm "$site"; fi
    rm "$old"
    echo "nginx sozlamasi xato chiqdi, avvalgi holat qaytarildi. Boshqa saytlarga ta'siri yo'q." >&2
    exit 1
  fi
  rm "$old"
  sudo systemctl reload nginx
}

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

# Baza nusxalari src'dan tashqarida turadi, deploy ularni o'chirmaydi.
if ! grep -q '^BACKUP_DIR=' .env; then echo "BACKUP_DIR=$PWD/backups" >> .env; fi

# Admin panel oddiy /admin/ da emas, taxmin qilib bo'lmaydigan manzilda turadi.
if ! grep -q '^ADMIN_PATH=' .env; then echo "ADMIN_PATH=boshqaruv-$(openssl rand -hex 4)" >> .env; fi
admin_path=$(sed -n 's/^ADMIN_PATH=//p' .env | tail -n 1)
if [[ ! $admin_path =~ ^[a-z0-9-]+$ || $admin_path =~ ^(en|api|media|maqolalar|yangiliklar|loyihalar|django-static|auth|kirish|royxat|parol|sozlamalar|profil|maxfiylik)$ ]]; then
  echo ".env faylidagi ADMIN_PATH yaroqsiz: kichik harf, raqam va chiziqcha bo'lsin, sayt sahifalarining nomi bo'lmasin." >&2
  exit 1
fi

echo "== Konteynerlar yig'ilyapti"
(cd src && docker compose --env-file ../.env up -d --build --wait)
# Nusxa skripti konteynerga fayl bo'lib ulangan: git pull'dan keyin yangisini faqat qayta yaratilgan konteyner ko'radi.
(cd src && docker compose --env-file ../.env up -d --no-deps --force-recreate --wait backup)
curl -fsS -o /dev/null http://127.0.0.1:3100/

if ! sudo test -e "/etc/letsencrypt/live/$domain/fullchain.pem"; then
  echo "== HTTPS sertifikati olinyapti"
  mkdir -p acme
  # Sertifikat hali yo'q, shuning uchun avval faylning faqat 80-port qismi qo'yiladi.
  sed '/^#https/,$d' src/ops/nginx.conf > nginx-http.conf
  install_site nginx-http.conf
  rm nginx-http.conf
  if ! sudo certbot certonly --non-interactive --webroot -w "$PWD/acme" \
    -d "$domain" -d "www.$domain" --deploy-hook "nginx -t && systemctl reload nginx"; then
    echo
    echo "Sertifikat olinmadi, sabab yuqorida. Ko'pincha domen hali yangi manzilni ko'rsatmaydi."
    echo "aHOST'dagi @ nomli A yozuvi shu bo'lishi kerak: $(hostname -I | awk '{print $1}')"
    echo "Bir ozdan keyin skriptni yana ishga tushiring."
    exit 1
  fi
fi

echo "== nginx sozlamasi qo'yilyapti"
sed "s/__ADMIN_PATH__/$admin_path/g" src/ops/nginx.conf > nginx-site.conf
install_site nginx-site.conf
rm nginx-site.conf

sleep 1
curl -fsS -o /dev/null --resolve "$domain:443:127.0.0.1" "https://$domain/"
echo "== Tayyor: https://$domain"
echo "== Admin panel: https://$domain/$admin_path/"
