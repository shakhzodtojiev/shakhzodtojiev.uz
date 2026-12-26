#!/usr/bin/env bash
# Run on the server by ops/deploy.sh. Safe to run again.
set -euo pipefail

domain=shakhzodtojiev.uz
site=/etc/nginx/sites-enabled/$domain
cd /var/www/shakhzodtojiev.uz

# If the new config fails the check, the old one is restored and nginx isn't reloaded.
install_site() {
  local old
  old=$(mktemp)
  if [ -e "$site" ]; then sudo cat "$site" > "$old"; fi
  sudo tee "$site" < "$1" > /dev/null
  if ! sudo nginx -t; then
    if [ -s "$old" ]; then sudo tee "$site" < "$old" > /dev/null; else sudo rm "$site"; fi
    rm "$old"
    echo "The nginx config is invalid, the previous one was restored. Other sites aren't affected." >&2
    exit 1
  fi
  rm "$old"
  sudo systemctl reload nginx
}

if [ ! -f .env ]; then
  echo "== Creating passwords"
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

# Backups live outside src, so a deploy doesn't delete them.
if ! grep -q '^BACKUP_DIR=' .env; then echo "BACKUP_DIR=$PWD/backups" >> .env; fi

# The admin panel isn't at plain /admin/ but at an address that can't be guessed.
if ! grep -q '^ADMIN_PATH=' .env; then echo "ADMIN_PATH=boshqaruv-$(openssl rand -hex 4)" >> .env; fi
admin_path=$(sed -n 's/^ADMIN_PATH=//p' .env | tail -n 1)
if [[ ! $admin_path =~ ^[a-z0-9-]+$ || $admin_path =~ ^(en|api|media|django-static|auth|articles|news|community|lessons|quizzes|open-source|contribute|ranking|projects|login|signup|password|settings|members|privacy|maqolalar|yangiliklar|hamjamiyat|loyihalar|kirish|royxat|parol|sozlamalar|profil|maxfiylik)$ ]]; then
  echo "ADMIN_PATH in .env is invalid: use lowercase letters, digits and hyphens, and not the name of a site page." >&2
  exit 1
fi

echo "== Building the containers"
(cd src && docker compose --env-file ../.env up -d --build --wait)
# The backup script is mounted into the container as a file: after an update only a recreated container sees the new one.
(cd src && docker compose --env-file ../.env up -d --no-deps --force-recreate --wait backup)
curl -fsS -o /dev/null http://127.0.0.1:3100/

if ! sudo test -e "/etc/letsencrypt/live/$domain/fullchain.pem"; then
  echo "== Getting the HTTPS certificate"
  mkdir -p acme
  # There is no certificate yet, so only the port 80 part of the file is installed first.
  sed '/^#https/,$d' src/ops/nginx.conf > nginx-http.conf
  install_site nginx-http.conf
  rm nginx-http.conf
  if ! sudo certbot certonly --non-interactive --webroot -w "$PWD/acme" \
    -d "$domain" -d "www.$domain" --deploy-hook "nginx -t && systemctl reload nginx"; then
    echo
    echo "No certificate was issued, see the reason above. Usually the domain doesn't point to this server yet."
    echo "The A record named @ at aHOST should be: $(hostname -I | awk '{print $1}')"
    echo "Run the script again in a little while."
    exit 1
  fi
fi

echo "== Installing the nginx config"
sed "s/__ADMIN_PATH__/$admin_path/g" src/ops/nginx.conf > nginx-site.conf
install_site nginx-site.conf
rm nginx-site.conf

sleep 1
curl -fsS -o /dev/null --resolve "$domain:443:127.0.0.1" "https://$domain/"
echo "== Done: https://$domain"
echo "== Admin panel: https://$domain/$admin_path/"
