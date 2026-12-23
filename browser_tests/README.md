# Браузерные регрессии

Нужны уже доступные в окружении Python Playwright и Chromium. Если используется
системный Chrome, задайте `CHROMIUM_EXECUTABLE` (абсолютный путь до исполняемого
файла). Playwright не входит в зависимости приложения: Python, запускающий pytest,
должен видеть его, при необходимости через `PYTHONPATH`.

```sh
npm run build
ENVIRONMENT=production uv run ./manage.py collectstatic --noinput
ENVIRONMENT=production uv run pytest browser_tests -q
```

`pytest-django` запускает отдельный HTTP-сервер и тестовую SQLite. Демоконтент,
учётная запись администратора и синтетические заявки существуют только в этой
базе. `collectstatic` готовит файлы в `static/` и базу не меняет. Прогон не требует
Vite dev server, `runserver`, реальных учётных записей или скриншотов.

Проверки охватывают публичные маршруты, Back/Forward и якоря, форму и запись в БД,
адаптивность/доступность основных элементов, цены и пустые состояния, Django Admin.
Ожидаемые 404 художественных заглушек из `ASSET_MANIFEST.md` не считаются ошибкой;
остальные сбои ресурсов, ошибки JavaScript и некорректные предупреждения проверяются.
