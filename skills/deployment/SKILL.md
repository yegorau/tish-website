---
name: deployment
description: Docker multi-stage build (backend/frontend/final), Granian WSGI server with static/media serving, entrypoint for migrations, env vars list, Artifactory mirrors for corporate environment.
---

# Docker, переменные окружения

## Dockerfile (multi-stage)

Три этапа: backend (uv pip install), frontend (npm run build), final (склейка).

```dockerfile
FROM python:3.14-alpine as backend
COPY pyproject.toml uv.lock* ./
RUN uv pip install --system --no-cache -r pyproject.toml

FROM node:22-alpine as frontend
COPY package.json package-lock.json ./
RUN npm install && npm run build

FROM python:3.14-alpine
RUN apk add --no-cache build-base libpq-dev
COPY --from=backend /usr/local/lib/python3.14/site-packages /usr/local/lib/python3.14/site-packages
COPY --from=backend /usr/local/bin /usr/local/bin
COPY . .
RUN mkdir -p /app/logs /app/static /app/media && chown -R django:django /app
COPY --chmod=0755 entrypoint.sh /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["granian", "--interface", "wsgi", "--host", "0.0.0.0", "--port", "8000", \
     "--workers", "1", "--blocking-threads", "4", "--backpressure", "32", \
     "--static-path-route", "/static", "--static-path-mount", "/app/static", \
     "--static-path-route", "/media", "--static-path-mount", "/app/media", \
     "tish.wsgi:application"]
```

## Granian

Granian — ASGI/WSGI-сервер на Python, заменяет Gunicorn + nginx. Обслуживает
статику и медиа напрямую через `--static-path-route` / `--static-path-mount`.

Entrypoint выполняет `migrate` и `collectstatic` при каждом запуске контейнера,
затем `exec` передаёт управление granian.

## Пользователь django

Непривилегированный пользователь `django` (uid=1001). Все процессы идут под ним.

## Переменные окружения

| Перемення       | Назначение                  | По умолчанию             |
|-----------------|-----------------------------|--------------------------|
| `SECRET_KEY`    | Django secret key           | `django-insecure-secret` |
| `DEBUG`         | Режим отладки               | `False`                  |
| `ENVIRONMENT`   | `production` / `development`| —                        |
| `DATABASE_URL`  | URL базы (postgres://...)   | SQLite                   |

## Artifactory / корпоративные зеркала

- PyPI: `https://art.x5.ru/artifactory/api/pypi/pypi/simple`
- Alpine: `https://art.x5.ru/artifactory/alpine-remote/v3.23/main`
- npm: `https://art.x5.ru/artifactory/api/npm/npm`
- Docker: `docker-registry.x5.ru`
