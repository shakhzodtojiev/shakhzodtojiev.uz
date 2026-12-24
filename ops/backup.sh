#!/bin/sh
# Bazadan har kuni nusxa oladi, oxirgi 14 tasini saqlaydi. "backup" konteyneri ichida ishlaydi.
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
  sleep 3600
done
