#!/bin/sh
set -e
python manage.py migrate --noinput
exec gunicorn config.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers "${DJANGO_WORKERS:-2}" \
  --timeout 30 \
  --access-logfile - \
  --no-control-socket
