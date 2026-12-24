#!/bin/sh
# Har kuni bazadan va rasmlardan nusxa oladi. "backup" konteyneri ichida ishlaydi.
# Bazaning oxirgi 14 ta, rasmlarning oxirgi 3 ta nusxasi saqlanadi. Yangilashdan oldin olingan
# oldin-*.dump nusxalari ham 14 kundan keyin o'chadi: maxfiylik sahifasida shunday va'da qilingan.
set -u
cd /backups
umask 077

while true; do
  # Konteyner qayta ishga tushsa, shu kungi nusxa ikkinchi marta olinmaydi.
  file="baza-$(date +%F).dump"
  if [ ! -s "$file" ]; then
    if pg_dump --format=custom --file="$file.tmp" && pg_restore --list "$file.tmp" > /dev/null; then
      mv "$file.tmp" "$file"
      echo "Nusxa olindi: $file"
      ls -1 baza-*.dump | sort -r | tail -n +15 | xargs -r rm --
    else
      rm -f "$file.tmp"
      echo "Nusxa olinmadi, bir soatdan keyin yana urinaman." >&2
    fi
  fi

  file="rasmlar-$(date +%F).tar.gz"
  if [ ! -s "$file" ] && [ -n "$(ls -A /media)" ]; then
    if tar -czf "$file.tmp" -C /media .; then
      mv "$file.tmp" "$file"
      echo "Nusxa olindi: $file"
      ls -1 rasmlar-*.tar.gz | sort -r | tail -n +4 | xargs -r rm --
    else
      rm -f "$file.tmp"
      echo "Rasmlardan nusxa olinmadi, bir soatdan keyin yana urinaman." >&2
    fi
  fi
  find . -maxdepth 1 -name 'oldin-*.dump' -mtime +13 -exec rm -f -- {} +
  sleep 3600
done
