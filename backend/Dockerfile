FROM python:3.15-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_NO_CACHE=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app
RUN pip install --no-cache-dir uv==0.11.32

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY . .
# The admin panel's CSS and JS. No database is needed, and the key is only for this command.
RUN DJANGO_SECRET_KEY=build python manage.py collectstatic --noinput

# The pictures folder: a Docker volume starts out with this ownership.
RUN useradd --uid 10001 --no-create-home django && mkdir media && chown django: media
USER django

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request as r; r.urlopen('http://127.0.0.1:8000/api/v1/health/', timeout=4)"
CMD ["./entrypoint.sh"]
