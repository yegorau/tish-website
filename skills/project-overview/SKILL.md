



---
name: project-overview
description: General description of the tish fullstack monolith project — Django 5 + 
  
    Vue 3
  
 + Inertia.js + 
  
    PrimeVue 4 (Aura theme)
  
 + Tailwind v4, goals, and stack overview.
---

# tish — Fullstack One-App Boilerplate

## Стек

| Слой      | Технология                                     |
|-----------|-------------------------------------------------|
| Бэкенд    | Django 5.2+, Python 3.14, Granian              |
| Фронтенд  | 
  
    Vue 3
  
 + TypeScript, Inertia.js v2   |
| UI        | 
  
    PrimeVue 4 (Aura theme)
  
, Tailwind CSS v4                    |
| Сборка    | Vite 8, django-vite                             |
| База      | SQLite (dev), PostgreSQL (prod через Docker)     |
| Пакеты    | uv (Python), npm (JS)                            |
| Инфра     | Docker multi-stage, Granian                      |

## Цели проекта

- **Modern Monolith** — один Django-проект без выделенных приложений, вся бизнес-логика в `tish/`.
- **SSR на Inertia** — без SPA-маршрутизации на клиенте, рендеринг через Inertia с Vue 3.
- **Минимум бойлерплейта** — CRUD, админка, auth, RAG-пайплайны — всё через Inertia-страницы.
- **Корпоративная среда** — Artifactory как зеркало пакетов, Docker-регистри X5.
