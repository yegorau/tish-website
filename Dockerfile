# Этап 1: Сборщик Python
FROM python:3.14-alpine AS backend

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_SYSTEM_PYTHON=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

RUN apk update && apk add --no-cache build-base libpq-dev

COPY pyproject.toml uv.lock* ./

RUN uv pip install --system --no-cache -r pyproject.toml

# Этап 2: Сборщик frontend
FROM node:22-alpine AS frontend

WORKDIR /app

COPY package.json package-lock.json tsconfig.json vite.config.ts ./
RUN npm install

COPY frontend/ frontend/
RUN npm run build

# Этап 3: Финальный образ
FROM python:3.14-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=tish.settings \
    PATH="/usr/local/bin:$PATH"

ENV ENVIRONMENT=production \
    DEBUG=false

WORKDIR /app

RUN addgroup -g 1001 django && \
    adduser -D -u 1001 -G django django

COPY --from=backend /usr/local/lib/python3.14/site-packages /usr/local/lib/python3.14/site-packages
COPY --from=backend /usr/local/bin /usr/local/bin
COPY --from=frontend /app/staticfiles/dist /app/staticfiles/dist

COPY . .

RUN mkdir -p /app/logs /app/static /app/media && \
    chown -R django:django /app && \
    chmod -R 755 /app

USER django

EXPOSE 8000

COPY --chmod=0755 entrypoint.sh /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["granian", "--interface", "wsgi", "--host", "0.0.0.0", "--port", "8000", \
     "--workers", "1", "--blocking-threads", "4", "--backpressure", "32", \
     "--static-path-route", "/static", "--static-path-mount", "/app/static", \
     "--static-path-route", "/media", "--static-path-mount", "/app/media", \
     "tish.wsgi:application"]
