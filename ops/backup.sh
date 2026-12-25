#!/bin/sh
# Backs up the database and the pictures every day. Runs inside the "backup" container.
# Keeps the last 14 database copies and the last 3 picture copies. The oldin-*.dump copies
# taken before an update are deleted after 14 days too, as the privacy page promises.
set -u
cd /backups
umask 077

while true; do
  # A restarted container doesn't take the same day's copy twice.
  file="baza-$(date +%F).dump"
  if [ ! -s "$file" ]; then
    if pg_dump --format=custom --file="$file.tmp" && pg_restore --list "$file.tmp" > /dev/null; then
      mv "$file.tmp" "$file"
      echo "Backup saved: $file"
      ls -1 baza-*.dump | sort -r | tail -n +15 | xargs -r rm --
    else
      rm -f "$file.tmp"
      echo "Database backup failed, trying again in an hour." >&2
    fi
  fi

  file="rasmlar-$(date +%F).tar.gz"
  if [ ! -s "$file" ] && [ -n "$(ls -A /media)" ]; then
    if tar -czf "$file.tmp" -C /media .; then
      mv "$file.tmp" "$file"
      echo "Backup saved: $file"
      ls -1 rasmlar-*.tar.gz | sort -r | tail -n +4 | xargs -r rm --
    else
      rm -f "$file.tmp"
      echo "Picture backup failed, trying again in an hour." >&2
    fi
  fi
  find . -maxdepth 1 -name 'oldin-*.dump' -mtime +13 -exec rm -f -- {} +
  sleep 3600
done
