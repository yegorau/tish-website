# ASSET_MANIFEST.md — манифест медиа-слотов «ТИШЬ»

Ведётся с этапа 0 согласно `SPEC.md` §10. Неподключённые слоты используют **подписанные заглушки** до отдельной поставки. Генерация художественных изображений кодовым агентом запрещена: художественная графика создаётся отдельно (ChatGPT) после согласования композиции, кодовый агент только интегрирует готовые файлы.

Поля: `id` — стабильный ключ; `usage` — секция/компонент; `aspect_ratio` — соотношение сторон; `recommended_resolution` — ориентир размера; `description` — что будет создано отдельно; `alt` — текст доступности; `status` — `placeholder` / `ready` / `integrated` / `unused`; `file_path` — путь для последующей замены.

Статусы на момент этапа 0: все слоты `placeholder`, файлов ещё нет — пути `file_path` зарезервированы (корень поставки медиа уточняется на этапе 2 при настройке media storage).

## Ключи первой очереди (по SPEC §10)

| id | usage | aspect_ratio | recommended_resolution | description | alt | status | file_path |
|---|---|---|---|---|---|---|---|
| `hero-background` | Главная / Hero, бывшая фоновая сцена | ≈16:9 | 2560×1440 | Туманное озеро среди соснового леса | Декоративный фон | unused | `frontend/public/images/hero/hero-misty-lake.png` |
| `hero-cabin-object` | Главная / Hero, бывший предметный слой (домик) | 3:4 | 1200×1600 | Скандинавский А-фрейм с альфа-каналом | Домик А-фрейм с тёплым светом в окнах | unused | `frontend/public/images/hero/hero-aframe-cabin.png` |
| `hero-pine-branch` | Главная / Hero, бывший декоративный слой | 3:2 | 1000×1000 | Ветка сосны с шишками и альфа-каналом | Декоративный слой | unused | `frontend/public/images/hero/hero-pine-branch.png` |
| `cabin-a-frame-cover` | Каталог и карточка домика `a-frame`, обложка | 4:3 | 1600×1200 | Экстерьер А-фрейма среди леса, дневной свет | Домик А-фрейм среди деревьев | placeholder | `media/assets/cabins/a-frame/cover.webp` |
| `cabin-a-frame-interior` | Страница домика `a-frame`, галерея интерьера | 4:3 | 1600×1200 | Интерьер: панорамное окно, дерево, минимализм | Интерьер домика с панорамным окном | placeholder | `media/assets/cabins/a-frame/interior-01.webp` |
| `territory-map` | Ключ подложки из SPEC §10, см. действующий `territory-map-background` | 16:9 | 1920×1080 | Лес, озеро и дорожки на схеме территории | Схема территории глэмпинга | placeholder | `media/assets/territory/map-base.webp` |
| `spa-cover` | Главная / «Дополнительные услуги», баня/чан | 4:3 | 1600×1200 | Баня или чан на улице, вечер, пар | Уличная баня вечером | placeholder | `media/assets/services/spa-cover.webp` |
| `gallery-evening-01` | Главная / галерея, группа «Вечер» | 3:2 | 1800×1200 | Вечерняя атмосфера: костровая зона/подсветка домиков | Вечер на территории глэмпинга | placeholder | `media/assets/gallery/evening-01.webp` |

## Фотографии Hero (этап 10.3)

| id | usage | aspect_ratio | resolution | description | alt | status | file_path |
|---|---|---|---|---|---|---|---|
| `hero-scene-01-architecture` | Главная / Hero, сцена 01 | ≈16:9 | 1672×941 | А-фрейм среди сосен с тёплым светом в окнах | Пустой (фон) | integrated | `frontend/public/images/hero/hero-scene-01-architecture.webp` |
| `hero-scene-02-forest` | Главная / Hero, сцена 02 | ≈16:9 | 1672×941 | Лесная тропа среди сосен | Пустой (фон) | integrated | `frontend/public/images/hero/hero-scene-02-forest.webp` |
| `hero-scene-03-lake` | Главная / Hero, сцена 03 | ≈16:9 | 1671×941 | Северное озеро в окружении леса | Пустой (фон) | integrated | `frontend/public/images/hero/hero-scene-03-lake.webp` |

Оригиналы в `hero-scenes/` содержат PNG, несмотря на расширение `.webp`. Публичные файлы — WebP без потерь; размеры и все RGB-пиксели совпадают с исходниками. Vite копирует их в `staticfiles/dist/images/hero/`, Django отдаёт по `/static/images/hero/`.

## Прежние дополнительные слои Hero (этап 10.1, больше не используются)

| id | usage | aspect_ratio | recommended_resolution | description | alt | status | file_path |
|---|---|---|---|---|---|---|---|
| `hero-stone-object` | Главная / Hero, бывший декоративный слой | 2:1 | — | Мшистый валун с растительностью и альфа-каналом | Декоративный слой | unused | `frontend/public/images/hero/hero-mossy-stone.png` |
| `hero-water-plane` | Главная / Hero, бывший водный слой | 3:1 | — | Отражения на озере с альфа-каналом | Декоративный слой | unused | `frontend/public/images/hero/hero-lake-reflection.png` |

Все пять старых PNG сохранены на прежних местах, но Hero их больше не запрашивает. `hero-atmosphere-accent` не используется.

## Последующие слоты (заполняются по мере проектирования секций, этапы 3–7)

| id | usage | aspect_ratio | recommended_resolution | description | alt | status | file_path |
|---|---|---|---|---|---|---|---|
| `cabin-barnhouse-cover` | Каталог, обложка `barnhouse` | 4:3 | 1600×1200 | Экстерьер барнхауса | Домик барнхаус | placeholder | `media/assets/cabins/barnhouse/cover.webp` |
| `cabin-panorama-cover` | Каталог, обложка `panorama` | 4:3 | 1600×1200 | Экстерьер дома с панорамным остеклением | Дом с панорамными окнами | placeholder | `media/assets/cabins/panorama/cover.webp` |
| `cabin-family-lodge-cover` | Каталог, обложка `family-lodge` | 4:3 | 1600×1200 | Семейный лодж, входная группа | Семейный лодж | placeholder | `media/assets/cabins/family-lodge/cover.webp` |
| `cabin-forest-cube-cover` | Каталог, обложка `forest-cube` | 4:3 | 1600×1200 | Компактный «куб» в лесу | Лесной куб — компактный домик | placeholder | `media/assets/cabins/forest-cube/cover.webp` |
| `cabin-lake-house-cover` | Каталог, обложка `lake-house` | 4:3 | 1600×1200 | Дом у воды, причал | Дом у озера | placeholder | `media/assets/cabins/lake-house/cover.webp` |
| `about-architecture-main` | Главная / «О пространстве» | 16:9 | 1920×1080 | Архитектурный дом среди хвойного леса, общий план территории | Архитектурный дом на территории глэмпинга среди хвойного леса | placeholder | `media/assets/space/about-01.webp` |
| `scenario-for-two` | Главная / «Сценарии отдыха», сценарий «Вдвоём у озера» | 16:9 | 1920×1080 | Вечер у воды вдвоём, тёплый свет домика на фоне | Вечер у озера вдвоём | placeholder | `media/assets/scenarios/for-two.webp` |
| `scenario-family` | Главная / «Сценарии отдыха», сценарий «Семейный уикенд» | 16:9 | 1920×1080 | Семья у дома, дневная активность на территории | Семейный отдых у домика | placeholder | `media/assets/scenarios/family.webp` |
| `scenario-company` | Главная / «Сценарии отдыха», сценарий «Компания у костра» | 16:9 | 1920×1080 | Костровая зона вечером, компания друзей | Компания у костра вечером | placeholder | `media/assets/scenarios/company.webp` |
| `scenario-quiet-day` | Главная / «Сценарии отдыха», сценарий «Тихий выходной» | 16:9 | 1920×1080 | Утро, туман над озером, тишина территории | Тихое утро у озера | placeholder | `media/assets/scenarios/quiet-day.webp` |
| `gallery-exterior-01` | Главная / галерея «Экстерьеры» | 3:2 | 1800×1200 | Экстерьер домика, деталь | Фасад домика крупным планом | placeholder | `media/assets/gallery/exterior-01.webp` |
| `gallery-interior-01` | Главная / галерея «Интерьеры» | 3:2 | 1800×1200 | Интерьер, деталь | Интерьер домика | placeholder | `media/assets/gallery/interior-01.webp` |
| `gallery-territory-01` | Главная / галерея «Территория» | 3:2 | 1800×1200 | Дорожка между домиками | Аллея на территории | placeholder | `media/assets/gallery/territory-01.webp` |
| `service-breakfast` | Услуги, завтрак | 4:3 | 1600×1200 | Завтрак/корзина у домика | Завтрак у домика | placeholder | `media/assets/services/breakfast.webp` |
| `service-rental` | Услуги, аренда инвентаря | 4:3 | 1600×1200 | Велосипеды/сапы/лыжи | Прокатный инвентарь | placeholder | `media/assets/services/rental.webp` |
| `service-chan` | Главная / «Дополнительные услуги», купель-чан | 4:3 | 1600×1200 | Купель-чан с паром на улице, вечер | Купель-чан на дровах | placeholder | `media/assets/services/chan.webp` |
| `service-campfire-set` | Главная / «Дополнительные услуги», костровый набор | 4:3 | 1600×1200 | Костровая чаша с дровами у домика, вечер | Костровая зона у домика | placeholder | `media/assets/services/campfire-set.webp` |
| `service-late-checkout` | Главная / «Дополнительные услуги», поздний выезд | 4:3 | 1600×1200 | Утро у домика, чемоданы у террасы, мягкий свет | Позднее утро у домика | placeholder | `media/assets/services/late-checkout.webp` |

## Правила замены

1. Замена выполняется владельцем/отдельной генерацией; кодовый агент только интегрирует готовые файлы и обновляет `status` → `ready` → `integrated`.
2. Формат поставки: WebP (или AVIF), сжатие без видимых артефактов; рекомендуется уложиться в ~300–500 КБ на кадр (уточнить после этапа 10).
3. `alt` уточняется после установки реального изображения, но до этого заглушки несут содержательный alt.
4. Медиаконтейнеры в вёрстке обязаны сохранять размер и пропорции без загруженного файла (SPEC §10).
5. Изображения стоматологического референса (`references/emal-recreation-kit/public/images/`) **запрещено** использовать на сайте — только идеи композиции.

## Шрифты

- **Manrope** (400/500/800) присутствует в референсе `references/emal-recreation-kit/public/fonts/` с лицензией OFL. Подключение локально — задача этапа 1 (дизайн-токены). Дополнение промежуточных весов — опционально, не блокирует этап 0.

## Территория (этап 6.2)

| id | usage | aspect_ratio | recommended_resolution | description | alt | status | file_path |
|---|---|---|---|---|---|---|---|
| `territory-map-background` | Главная / подложка схемы территории | 16:9 | 1920×1080 | Лесные зоны, береговая линия, озеро и дорожки | Декоративная подложка, пустой `alt` | placeholder | `media/assets/territory/map-base.webp` |
| `territory-point-cabin` | Карточка точки / домик | 16:9 | 1600×900 | Архитектурный дом на территории | Архитектурный дом среди леса | placeholder | `media/assets/territory/point-cabin.webp` |
| `territory-point-sauna` | Карточка точки / баня | 16:9 | 1600×900 | Баня на дровах на территории | Баня на дровах | placeholder | `media/assets/territory/point-sauna.webp` |
| `territory-point-campfire` | Карточка точки / костровая зона | 16:9 | 1600×900 | Общая костровая чаша между домами | Костровая чаша между домами | placeholder | `media/assets/territory/point-campfire.webp` |
| `territory-point-pier` | Карточка точки / причал | 16:9 | 1600×900 | Деревянный причал и берег озера | Деревянный причал на озере | placeholder | `media/assets/territory/point-pier.webp` |

Подложка заменяет SVG с `viewBox="0 0 960 540"` внутри того же слоя 16:9. Кадр должен заполнять эти границы безобрезки и включать только фон схемы. Интерактивные кнопки накладываются поверх него по координатам из Django. В карточке `asset_key` точки имеет приоритет над слотом её типа.

## Галерея и атмосфера (этап 7)

| id | usage | aspect_ratio | recommended_resolution | description | alt | status | file_path |
|---|---|---|---|---|---|---|---|
| `gallery-architecture` | Главная / галерея, открывающий кадр | 16:9 | 1920×1080 | Дом на опушке, архитектура и окружающие сосны одним планом | Архитектурный дом на опушке соснового леса | placeholder | `media/assets/gallery/architecture.webp` |
| `gallery-interior` | Главная / галерея, интерьер | 3:4 | 1200×1600 | Дерево и панорамное окно, мягкий утренний свет | Деревянный интерьер домика с панорамным окном | placeholder | `media/assets/gallery/interior.webp` |
| `gallery-forest` | Главная / галерея, лес | 3:4 | 1200×1600 | Вертикальный кадр тропы и сосен | Узкая тропа между соснами по дороге к озеру | placeholder | `media/assets/gallery/forest.webp` |
| `gallery-lake` | Главная / галерея, вода | 16:9 | 1920×1080 | Утренний туман над озером, береговая линия | Лесное озеро в утреннем тумане | placeholder | `media/assets/gallery/lake.webp` |
| `gallery-evening` | Главная / галерея, вечер | 4:3 | 1600×1200 | Терраса, тёплые окна в сумерках | Домик и терраса в тёплом вечернем свете | placeholder | `media/assets/gallery/evening.webp` |

Активные демослоты этапа 7 — пять записей выше; ключи `gallery-*-01` оставлены как резервы спецификации.
До поставки `GalleryImage.image_path` пуст: вёрстка использует `image_key` для подписи заглушки и не запрашивает отсутствующий файл.
Для подключения кадра разместите готовый файл по указанному пути и заполните `image_path` в Django Admin, например `/media/assets/gallery/architecture.webp`.
В режиме `DEBUG=True` Django раздаёт локальные медиа, в production `/media/` должен обслуживать веб-сервер или хранилище за маршрутом сайта.
