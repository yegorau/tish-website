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
| `cabin-a-frame-cover` | Колесо, каталог и детали `a-frame` | ≈16:9 | 1672×941 | Экстерьер А-фрейма среди леса, дневной свет | Экстерьер домика «А-фрейм» | integrated | `tish/static/images/cabins/cabin-a-frame-cover.png` |
| `cabin-a-frame-interior` | Страница домика `a-frame`, галерея интерьера | 4:3 | 1600×1200 | Интерьер: панорамное окно, дерево, минимализм | Интерьер домика с панорамным окном | placeholder | `media/assets/cabins/a-frame/interior-01.webp` |
| `territory-map` | Ключ подложки из SPEC §10, см. действующий `territory-map-background` | 16:9 | 1920×1080 | Лес, озеро и дорожки на схеме территории | Схема территории глэмпинга | placeholder | `media/assets/territory/map-base.webp` |
| `spa-cover` | Прежний резервный слот бани/чана | 4:3 | 1600×1200 | Баня или чан на улице, вечер, пар | Уличная баня вечером | unused | `media/assets/services/spa-cover.webp` |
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
| `cabin-barnhouse-cover` | Колесо, каталог и детали `barnhouse` | ≈16:9 | 1672×941 | Экстерьер барнхауса | Экстерьер домика «Барнхаус» | integrated | `tish/static/images/cabins/cabin-barnhouse-cover.png` |
| `cabin-panorama-cover` | Колесо, каталог и детали `panorama` | ≈16:9 | 1671×941 | Экстерьер дома с панорамным остеклением | Экстерьер домика «Панорама» | integrated | `tish/static/images/cabins/cabin-panorama-cover.png` |
| `cabin-family-lodge-cover` | Колесо, каталог и детали `family-lodge` | ≈16:9 | 1671×941 | Семейный лодж, входная группа | Экстерьер домика «Семейный лодж» | integrated | `tish/static/images/cabins/cabin-family-lodge-cover.png` |
| `cabin-forest-cube-cover` | Колесо, каталог и детали `forest-cube` | ≈16:9 | 1671×941 | Компактный «куб» в лесу | Экстерьер домика «Лесной куб» | integrated | `tish/static/images/cabins/cabin-forest-cube-cover.png` |
| `cabin-lake-house-cover` | Колесо, каталог и детали `lake-house` | ≈16:9 | 1670×941 | Дом у воды, причал | Экстерьер домика «Дом у воды» | integrated | `tish/static/images/cabins/cabin-lake-house-cover.png` |
| `about-architecture-main` | Главная / «О пространстве», галерея `gallery-architecture` | 16:9 | 1920×1080 | Архитектурный дом среди хвойного леса | Архитектурный дом на опушке соснового леса | integrated | `tish/static/images/about/about-architecture-main.png` |
| `scenario-for-two` | Сценарий `for-two`, обложка `lake-house` | 16:9 | 1920×1080 | Дом у воды | Экстерьер домика «Дом у воды» | integrated | `tish/static/images/cabins/cabin-lake-house-cover.png` |
| `scenario-family` | Сценарий `family-weekend`, обложка `family-lodge` | 16:9 | 1920×1080 | Семейный лодж | Экстерьер домика «Семейный лодж» | integrated | `tish/static/images/cabins/cabin-family-lodge-cover.png` |
| `scenario-company` | Сценарий `company`, общий кадр костровой зоны | 16:9 | 1920×1080 | Костровая зона | Горящий костёр в зоне отдыха среди сосен | integrated | `tish/static/images/atmosphere/atmosphere-campfire.png` |
| `scenario-quiet-day` | Сценарий `quiet-day`, вторая сцена Hero | 16:9 | 1920×1080 | Лесная тропа | Узкая тропа между соснами по дороге к озеру | integrated | `frontend/public/images/hero/hero-scene-02-forest.webp` |
| `gallery-exterior-01` | Главная / галерея «Экстерьеры» | 3:2 | 1800×1200 | Экстерьер домика, деталь | Фасад домика крупным планом | placeholder | `media/assets/gallery/exterior-01.webp` |
| `gallery-interior-01` | Главная / галерея «Интерьеры» | 3:2 | 1800×1200 | Интерьер, деталь | Интерьер домика | placeholder | `media/assets/gallery/interior-01.webp` |
| `gallery-territory-01` | Главная / галерея «Территория» | 3:2 | 1800×1200 | Дорожка между домиками | Аллея на территории | placeholder | `media/assets/gallery/territory-01.webp` |
| `service-breakfast` | Услуга `breakfast` | 4:3 | 1600×1200 | Завтрак у домика | Завтрак у домика | integrated | `tish/static/images/services/service-breakfast.png` |
| `service-rental` | Услуга `rental` | 4:3 | 1448×1086 | Велосипеды/сапы/лыжи | Прокатный инвентарь | integrated | `tish/static/images/services/service-rental.png` |
| `service-chan` | Услуга `chan` | 4:3 | 1600×1200 | Уличная купель-чан | Уличная купель-чан | integrated | `tish/static/images/services/service-chan.png` |
| `service-campfire-set` | Услуга `campfire-set`, общий кадр костровой зоны | 4:3 | 1600×1200 | Костровая зона | Горящий костёр в зоне отдыха среди сосен | integrated | `tish/static/images/atmosphere/atmosphere-campfire.png` |
| `service-late-checkout` | Услуга `late-checkout`, кадр `gallery-interior` | 4:3 | 1600×1200 | Деревянный интерьер с панорамным окном | Деревянный интерьер домика с панорамным окном | integrated | `tish/static/images/gallery/gallery-interior-panorama.png` |

## Обложки домиков (этап 10.4)

Шесть обложек лежат в `tish/static/images/cabins/`. Django Staticfiles находит их в приложении `tish` и публикует по `/static/images/cabins/`. Файлы из `cabin-covers/` содержат PNG и скопированы побайтно с расширением `.png`.

Каждая обложка привязана к `Cabin.slug` через существующую запись `CabinImage` с `is_cover=True`. В Django Admin в поле «Путь к файлу» можно указать публичный путь к уже размещённому изображению и при необходимости изменить alt-текст. Загрузка и выбор файла через эту форму не предусмотрены.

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
| `territory-point-cabin` | Карточки шести точек / обложки связанных домиков | 16:9 | 1600×900 | Экстерьер соответствующего домика | Alt обложки `CabinImage` | integrated | `tish/static/images/cabins/` |
| `territory-point-sauna` | Карточка бани / фото услуги `banya` | 16:9 | 1600×900 | Дровяная баня | Дровяная баня на территории глэмпинга | integrated | `tish/static/images/services/service-banya.png` |
| `territory-point-campfire` | Карточка костровой зоны / `asset_key=atmosphere-campfire` | 16:9 | 1600×900 | Общий кадр костровой зоны | Горящий костёр в зоне отдыха среди сосен | integrated | `tish/static/images/atmosphere/atmosphere-campfire.png` |
| `territory-point-parking` | Карточка точки / `asset_key=territory-parking` | 16:9 | 1672×941 | Гостевая парковка у входа | Гостевая парковка у входа на территорию | integrated | `tish/static/images/territory/territory-parking.webp` |
| `territory-point-pier` | Карточка точки / `asset_key=territory-pier` | 16:9 | 1672×941 | Деревянный причал и берег озера | Деревянный причал на озере | integrated | `tish/static/images/territory/territory-pier.webp` |

Подложка заменяет SVG с `viewBox="0 0 960 540"` внутри того же слоя 16:9. Кадр должен заполнять эти границы безобрезки и включать только фон схемы. Интерактивные кнопки накладываются поверх него по координатам из Django. Фото подключаются отдельно в панели. Исходная техническая SVG-карта остаётся на месте. Все десять точек территории подключены к фотографиям.

## Галерея и атмосфера (этап 7)

| id | usage | aspect_ratio | recommended_resolution | description | alt | status | file_path |
|---|---|---|---|---|---|---|---|
| `gallery-architecture` | Главная / галерея, открывающий кадр | 16:9 | 1920×1080 | Дом на опушке, архитектура и окружающие сосны одним планом | Архитектурный дом на опушке соснового леса | integrated | `tish/static/images/about/about-architecture-main.png` |
| `gallery-interior` | Главная / галерея, интерьер | 3:4 | 1200×1600 | Дерево и панорамное окно, мягкий утренний свет | Деревянный интерьер домика с панорамным окном | integrated | `tish/static/images/gallery/gallery-interior-panorama.png` |
| `gallery-forest` | Главная / галерея, лес | 3:4 | 1200×1600 | Горизонтальная сцена Hero, кадрированная в карточке 3:4 | Узкая тропа между соснами по дороге к озеру | integrated | `frontend/public/images/hero/hero-scene-02-forest.webp` |
| `gallery-lake` | Главная / галерея, вода | 16:9 | 1920×1080 | Утренний туман над озером, береговая линия | Лесное озеро в утреннем тумане | integrated | `frontend/public/images/hero/hero-scene-03-lake.webp` |
| `gallery-evening` | Главная / галерея, вечер | 4:3 | 1600×1200 | Терраса, тёплые окна в сумерках | Домик и терраса в тёплом вечернем свете | integrated | `tish/static/images/gallery/gallery-evening-aframe.png` |

Активные демослоты этапа 7 — пять записей выше; ключи `gallery-*-01` оставлены как резервы спецификации.
В существующих демозаписях `image_path` заполнен. В Django Admin можно указать другой локальный публичный путь (`/static/...` или `/media/...`); пустой путь оставляет заглушку.

## Фотографии секций (этап 10.5)

Публичные файлы лежат в `tish/static/images/` и раздаются Django Staticfiles по `/static/images/`. Все семь исходников из `site-media/` оказались PNG независимо от имени; файлы проверены декодированием и скопированы побайтно, без перекодирования. Вместо `about-architecture-main.webp` и `service-banya.webp` поставлены `about-architecture-main.png` и `service-banya.webp.png`. Исходники сохранены.

| Файл (относительно `tish/static/images/`) | Размер | Использование | Статус |
|---|---:|---|---|
| `about/about-architecture-main.png` | 1672×941 | «О пространстве», `gallery-architecture` | integrated |
| `atmosphere/atmosphere-campfire.png` | 1670×941 | `company`, `campfire-set`, точка `campfire` | integrated |
| `services/service-banya.png` | 1448×1086 | `banya`, точка `sauna` | integrated |
| `services/service-chan.png` | 1448×1086 | `chan` | integrated |
| `services/service-breakfast.png` | 1448×1086 | `breakfast` | integrated |
| `services/service-rental.png` | 1448×1086 | `rental` | integrated |
| `gallery/gallery-interior-panorama.png` | 1086×1448 | `gallery-interior`, `late-checkout` | integrated |
| `gallery/gallery-evening-aframe.png` | 1672×941 | `gallery-evening` | integrated |
| `territory/territory-parking.webp` | 1672×941 | точка `parking` | integrated |
| `territory/territory-pier.webp` | 1672×941 | точка `pier` | integrated |

Два файла территории из поставки `site-media/` (этап 10.6) внутри содержат PNG 1672×941 независимо от расширения `.webp`; скопированы побайтно с прежними именами. Исходники сохранены.

Обложки `lake-house` и `family-lodge` в сценариях и все шесть обложек на карте используют пути из существующих `CabinImage`. Лес (`quiet-day`, `gallery-forest`) и озеро (`gallery-lake`) используют существующие WebP Hero. Чтобы Django раздавал их по тем же путям при локальном запуске, сначала выполните `npm run build`: файлы из `frontend/public/` попадают в `staticfiles/dist/`. Все шесть услуг подключены к фотографиям, включая `rental` (`service-rental.png`, исходник `site-media/service-rental.webp` — внутри PNG, скопирован побайтно с исправленным расширением). Все десять точек территории подключены к фотографиям; незаполненных медиаслотов территории нет.
