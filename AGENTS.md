




# AGENTS.md — Руководство для AI-агентов

## Стек проекта (актуальный)

| Слой      | Технология                                                |
|-----------|-----------------------------------------------------------|
| Бэкенд    | Django 5.2+, Python 3.14, Granian                         |
| Фронтенд  | Vue 3 + TypeScript, Inertia.js v2                         |
| UI        | PrimeVue (Aura), Tailwind CSS v4                           |
| Сборка    | Vite 6, django-vite                                       |
| База      | SQLite (dev), PostgreSQL (prod через Docker)              |
| Пакеты    | uv (Python), npm (JS)                                     |
| Инфра     | Docker multi-stage, Granian                               |

## Структура проекта

```
tish/                  # Django-пакет (монолит, без приложений)
  settings.py
  urls.py
  views.py                     # Inertia-вьюхи
  templates/
    index.html                 # Inertia layout (корневой шаблон)
frontend/                      # Vue 3 + Inertia (Vite root)
  main.ts                      # Точка входа
  style.css                    # Tailwind v4 и дизайн-токены
  pages/                       # Страницы Inertia
  components/                  # UI и макет
skills/                        # Инструкции по кодстайлу и паттернам
deploy/                        # Docker конфиги
```

## Архитектура: Modern Monolith

- Один Django-проект `tish/`, **без выделенных приложений** (нет `apps.py`).
- Весь код в корневом пакете: модели, вьюхи, URL-ы.
- Нет REST API — все страницы через `inertia.render(request, 'PageName', props)`.
- Нет DRF-сериализаторов — пропсы передаются как dict или `dataclasses.asdict()`.

### Поток запроса

```
Browser → Django → inertia.render('Page', props) → templates/index.html → Vue 3 (Inertia client)
                                  ↓
                            django-vite (dev: HMR, prod: staticfiles)
```

## Фронтенд-паттерны

Фронтенд-паттерны описаны в `skills/frontend-vue/SKILL.md`. Примеры Vue есть в `common-tasks`, `inertia-rules`, `testing-django-vue`.

## Навыки (skills/) и когда их применять

### project-overview
**Файл:** `skills/project-overview/SKILL.md`
**Когда:** Первичное знакомство с проектом. Общая архитектура и цели.

### django-architecture
**Файл:** `skills/django-architecture/SKILL.md`
**Когда:** Создание новых вьюх, URL-маршрутов, структуры страниц.
**Применение:** Паттерн Inertia-вьюх, структура страниц, поток запросов. Страницы Vue находятся в `frontend/pages/`.

### django-best-practices
**Файл:** `skills/django-best-practices/SKILL.md`
**Когда:** Определение моделей, написание вьюх, ORM-запросов, middleware.
**Применение:** Модели (`drone_motors/models.py`), dataclass для пропсов, ORM-паттерны, middleware ordering — **полностью актуально**.

### code-style
**Файл:** `skills/code-style/SKILL.md`
**Когда:** Любая генерация кода — Python и TypeScript.
**Применение:** Python (Ruff, snake_case, аннотации) — **актуально**. Django-специфика (urls, views, models) — **актуально**. Inertia-специфика (PascalCase страницы) — **актуально**. TypeScript-часть — Vue SFC (`.vue`) и Composition API (`<script setup lang="ts">`).

### common-tasks
**Файл:** `skills/common-tasks/SKILL.md`
**Когда:** CRUD, авторизация, поиск, пагинация, загрузка файлов.
**Применение:** Python-паттерны (вьюхи, ORM, redirect) — **актуально**. Vue-шаблоны используют `<template>`, `useForm` и `router` из `@inertiajs/vue3`.

### inertia-rules
**Файл:** `skills/inertia-rules/SKILL.md`
**Когда:** Роутинг, shared data, формы, flash-уведомления, CSRF.
**Применение:** Серверная часть (Python, `inertia.render`, `share()`) — **полностью актуально**. Клиентская часть — `Link`, `useForm`, `usePage().props` из `@inertiajs/vue3`.

### security
**Файл:** `skills/security/SKILL.md`
**Когда:** CSRF, CORS, XSS, валидация файлов, rate limiting.
**Применение:** **Полностью актуально** — серверная безопасность не зависит от фреймворка фронта.

### testing-django-vue
**Файл:** `skills/testing-django-vue/SKILL.md`
**Когда:** Написание тестов.
**Применение:** Python-тесты (pytest, test views, test models) — **актуально**. Vue-тесты — Vitest + `@vue/test-utils`.

### deployment
**Файл:** `skills/deployment/SKILL.md`
**Когда:** Docker, Granian, переменные окружения.
**Применение:** **Полностью актуально** — Docker multi-stage, Granian, переменные окружения.

### frontend-vue
**Файл:** `skills/frontend-vue/SKILL.md`
**Когда:** Фронтенд-компоненты, стилизация, Vite-конфиг, страницы Vue + Inertia.
**Применение:** Vue 3 Composition API, PrimeVue, Tailwind v4, `@inertiajs/vue3`, типизация пропсов, навигация и формы.

## Паттерны для генерации кода

### Inertia-вьюха (Python)

```python
from inertia import render
from django.shortcuts import get_object_or_404

def page_name(request):
    return render(request, 'PageName', {'key': value})
```

### Vue-компоненты, формы и навигация

Используй Vue SFC (`<script setup lang="ts">`, `<template>`) и клиент `@inertiajs/vue3`. Примеры типизации пропсов, форм и навигации — в `skills/frontend-vue/SKILL.md` и `skills/inertia-rules/SKILL.md`.

## Команды

```bash
make dev          # Запуск backend (:8000) + frontend (:5173)
make dev-backend  # Только Django dev-сервер
make dev-frontend # Только Vite dev-сервер
make build        # Сборка для production
make test         # Backend тесты (pytest)
make lint         # Linting (ruff + mypy)
```

## Чек-лист перед коммитом

1. Python: `uv run ruff check` — нет ошибок линтера
2. Python: аннотации типов на новых функциях
3. TypeScript: `npm run build` — нет ошибок компиляции
4. Vue: страницы в `frontend/pages/`, переиспользуемые компоненты в `frontend/components/`
5. Inertia: имя страницы в `render()` совпадает с именем компонента
6. Без секретов и ключей в коде

## Логирование запросов

Все пользовательские запросы последовательно записываются в файл `.history/queries.md`. Формат:

```markdown
## YYYY-MM-DD HH:MM — <краткое описание запроса>

<полный текст запроса>

---
```

Пример:

```markdown
## 2025-07-21 14:30 — Исправление ошибки preamble

Исправь ошибку при запуске
```
Uncaught Error: @vitejs/plugin-react can't detect preamble. Something is wrong.
```

---
```

Запись ведётся **после каждого пользовательского запроса** (append в конец файла). Файл создаётся автоматически при первом запросе.
