# FRONTEND_DATA_CONTRACT.md — контракт данных backend → Vue (Inertia)

Действующий контракт Django → Vue через `inertia.render()` для главной,
каталога, страниц домиков и публичной страницы 404.

Источник полей — `tish/models.py`; сериализация — `tish/serializers.py`;
вьюхи и маршруты — `tish/views.py`, `tish/urls.py`.

## Общие правила контракта

1. **Транспорт:** только Inertia v2 (`inertia-django` 2.0.0). REST API нет и не планируется.
2. **Имена ключей:** пропсы передаются в `snake_case` **как есть** — установленный
   пакет `inertia-django` НЕ конвертирует их в camelCase (в `skills/code-style/SKILL.md`
   про автоконвертацию — устаревшая информация). Vue-компоненты должны использовать
   `snake_case`-пропсы (`max_guests`, `price_from`, …) либо явно маппить их при
   типизации `defineProps`.
3. **Публикация:** во всех пропсах — только опубликованные сущности
   (`is_published=True` через менеджер `.published()`). Исключение: `CabinImage`
   публикации не имеет, изображения передаются целиком. Домики со скрытым типом
   не показываются в каталоге, на главной, в связях и в форме; их URL возвращает 404.
4. **Деньги:** цены сериализуются десятичной строкой с двумя знаками — `"7500.00"`
   (тип JSON `string` или `null`, когда цена не задана). Это намеренно: не float.
   Форматирование (разделители, «₽/сутки») — задача frontend.
   `price_is_demo: true` означает тестовую цену — показывать пометку «цена демо».
5. **Пути изображений:** `file_path` / `image_path` указывают на слоты из `ASSET_MANIFEST.md`.
   Обложки `CabinImage` используют публичные пути сайта, например `/static/images/cabins/cabin-a-frame-cover.png`.
   Для обложки путь без начального `/` также читается от корня сайта. Пустой путь и ошибка загрузки показывают медиазаглушку.
   С этапа CMS 2: если владелец загрузил файл через Django Admin (опциональные
   `ImageField`-поля `CabinImage.image`, `Service.image`, `StayScenario.image`,
   `GalleryImage.image`, `TerritoryPoint.image`), сериализатор отдаёт его URL вида
   `/media/<раздел>/<uuid>.<расширение>` в том же поле `file_path` / `image_path`.
   Приоритет: загруженный файл → старый путь из `ASSET_MANIFEST.md` → медиазаглушка.
   Разделение на фронтенде не требуется.
6. **Сортировка:** домики, удобства, услуги, сценарии — по `sort_order, id`
   (умолчание моделей); изображения — по `sort_order, id`, обложка — `is_cover=true`.
7. **URL:** маршруты именованные — `cabins` (`/cabins/`), `cabin_detail`
   (`/cabins/<slug>/`). На клиенте использовать `<Link>` из `@inertiajs/vue3`.

## Маршрут 0: главная `/`

- Метод: GET. Вьюха: `index`. Компонент Inertia: **`Index`**.
- Props:

```jsonc
{
  "name": "Tish",            // служебный пропс шаблона (совместимость)
  "cabins": [ /* CabinCardData[] — только опубликованные домики, по sort_order, id */ ],
  "scenarios": [ /* ScenarioListData[] — только опубликованные сценарии, по sort_order, id (этап 5.2) */ ],
  "services": [ /* ServiceData[] — только опубликованные услуги, по sort_order, id (этап 5.3) */ ],
  "territory_points": [ /* TerritoryPointData[] — только опубликованные точки, по sort_order, id (этап 6.1) */ ],
  "gallery_images": [ /* GalleryImageData[] — только опубликованные кадры, по sort_order, id (этап 7) */ ],
  "faq_items": [ /* FAQItemData[] — только опубликованные вопросы, по sort_order, id (этап 8) */ ],
  "booking_action": "/booking/request/", // POST формы (имя маршрута: booking_request)
  "booking_cabin": "",                 // публичный slug из ?cabin=… либо пустая строка
  "csrf_token": "…",                    // маскированный токен Django для X-CSRFToken
  "booking_received": false,           // true однократно после успешной отправки
  "errors": {}                          // ошибки полей формы после неуспешной отправки
}
```

- Пропс `services` (этап 5.3) — независимый список всех опубликованных
  услуг (`Service.objects.published()`, сортировка `sort_order, id` —
  умолчание модели). Формат элементов — `ServiceData` (см. ниже): `slug`,
  `name`, `description`, `price` (строка `"3500.00"` или `null`),
  `price_type` (`fixed` | `per_person` | `per_hour` | `free`), `image_key`,
  `image_path` (могут быть `""` — frontend показывает медиазаглушку).
  Форматирование цены (разделители, «₽/час», «По запросу» для `price: null`,
  «Бесплатно» для `price_type: "free"`) — задача frontend.

- Пропс `territory_points` (этап 6.1) — точки схематичной SVG-карты
  территории: `TerritoryPoint.objects.published()` (сортировка
  `sort_order, id`), связи `cabin`/`service` через `select_related`.
  Формат элементов — `TerritoryPointData` (см. ниже). Координаты
  `x_percent`/`y_percent` — нормализованные проценты схемы (число 0–100,
  точность 2 знака), **независимые от размера экрана**: позиция точки
  на схеме сохраняется при любом масштабировании карты. Разметка точки
  на схеме: `left: x_percent%`, `top: y_percent%` относительно контейнера
  карты. `cabin` и `service` — `null`, если связь не задана **или**
  связанный объект снят с публикации. Сам интерфейс карты — этап 6.2,
  на этом этапе backend-only.

- Пропс `gallery_images` (этап 7) — `GalleryImageData[]` с опубликованными
  кадрами в порядке `sort_order, id`. Если кадров нет или в `SiteSettings`
  отключена галерея, приходит `[]`, и Vue скрывает секцию `#gallery`.
  При отсутствии записи настроек галерея включена. Медиазаглушка используется,
  когда путь пуст, не является локальным или файл не загрузился.

- `faq_items`: `[{ id: number, question: string, answer: string }]`. Вопросы
  редактируются в Django Admin, ответы отображаются как обычный текст. Если список
  пуст или выключен `SiteSettings.enable_faq`, секция `#faq` скрывается.
- Форма `#booking` использует уже переданные `cabins` (`slug`, `name`);
  отдельного списка домиков и публичного списка заявок нет. Детальная страница ведёт
  на `/?cabin=<slug>#booking`; форма предварительно выбирает `booking_cabin`, но гость
  может изменить выбор. Неизвестный или снятый с публикации slug игнорируется.

## Отправка заявки `POST /booking/request/`

Inertia `useForm` отправляет `multipart/form-data` с `X-CSRFToken`. Django
принимает имя `name` (до 120 символов), `phone` (до 40 символов, 7–15 цифр),
опциональный `cabin` (slug опубликованного домика), `guests` (целое 1–32767,
не больше вместимости выбранного домика),
опциональные `check_in`, `check_out` (`YYYY-MM-DD`, обе или ни одной),
опциональный `comment` (до 2000 символов) и обязательное `consent: "1"`.
Даты проверяются по часовому поясу сайта: обе не раньше текущей даты,
выезд позже заезда. Форма не проверяет доступность домиков и не бронирует их.

Валидный запрос сохраняется как `BookingRequest` со статусом `new`.
И успех, и ошибка валидации возвращают `303` на `/`: следующий GET передаёт
однократный `booking_received: true` или `errors: { поле: "сообщение" }`.
В ответах и сессионном результате нет значений отправленных полей; при ошибке
их сохраняет локальное состояние формы. Без корректного CSRF запрос получает
`403`, GET на endpoint — `405`. Обновление главной не повторяет POST.

## Маршрут 1: каталог `/cabins/`

- Метод: GET. Вьюха: `cabins_index`. Компонент Inertia: **`Cabins/Index`**.
- Props:

```jsonc
{
  "cabins": [ /* CabinCardData, см. ниже — только опубликованные домики */ ]
}
```

## Маршрут 2: страница домика `/cabins/<slug>/`

- Метод: GET. Вьюха: `cabin_detail`. Компонент Inertia: **`Cabins/Show`**.
- Props:

```jsonc
{
  "cabin": { /* CabinDetailData, см. ниже */ }
}
```

- Неизвестный или неопубликованный `slug` → ответ **404** с компонентом
  **`Errors/NotFound`** и пропсом `{ "slug": "<запрошенный slug>" }`.
  Inertia-клиент получает страницу с HTTP-статусом 404 (не редирект).
  Другие несуществующие URL при `DEBUG=False` используют этот компонент с `slug: ""`.

## Структуры данных (dataclass-ы `tish/serializers.py`)

### CabinCardData — карточка домика (список)

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `slug` | string | `Cabin.slug` | уникальный, из SPEC |
| `name` | string | `Cabin.name` | |
| `short_description` | string | `Cabin.short_description` | может быть `""` |
| `max_guests` | number | `Cabin.max_guests` | вместимость |
| `area_sqm` | number \| null | `Cabin.area_sqm` | площадь, м² |
| `price_from` | string \| null | `Cabin.price_from` | `"7500.00"` |
| `price_is_demo` | boolean | `Cabin.price_is_demo` | в seed всегда `true` |
| `url` | string | `reverse('cabin_detail')` | `/cabins/<slug>/` |
| `cabin_type` | CabinTypeData | `Cabin.cabin_type` | |
| `cover` | ImageData \| null | обложка `CabinImage` | null, если обложки нет |
| `amenities` | AmenityData[] | `Cabin.amenities` | **только опубликованные** |

### CabinDetailData — страница домика (расширяет карточку)

Все поля `CabinCardData` плюс:

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `description` | string | `Cabin.description` | развёрнутое описание, может быть `""` |
| `images` | ImageData[] | `Cabin.images` | вся галерея, по `sort_order` |
| `services` | ServiceData[] | `Cabin.services` | **только опубликованные** |
| `scenarios` | ScenarioData[] | `Cabin.scenarios` | **только опубликованные** |
| `meta_title` | string | `Cabin.meta_title` | SEO, может быть `""` |
| `meta_description` | string | `Cabin.meta_description` | SEO, может быть `""` |

### CabinTypeData

| Поле | Тип JSON | Источник |
|---|---|---|
| `slug` | string | `CabinType.slug` |
| `name` | string | `CabinType.name` |

### AmenityData (удобства)

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `slug` | string | `Amenity.slug` | стабильный ключ |
| `name` | string | `Amenity.name` | |
| `icon` | string | `Amenity.icon` | значение из `ICON_CHOICES`: `wifi`, `view`, `fire`, `shower`, `kitchen`, `bbq`, `parking`, `conditioner`, `terrace`, `firewood` |

### ImageData (изображения)

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `asset_key` | string | `CabinImage.asset_key` | уникальный ключ ассета |
| `file_path` | string | `CabinImage.file_path` | публичный путь на сайте либо зарезервированный путь неподключённого слота |
| `alt` | string | `CabinImage.alt` | может быть `""` |
| `category` | string | `CabinImage.category` | `exterior`, `interior`, `territory`, `evening` |
| `is_cover` | boolean | `CabinImage.is_cover` | ровно одна обложка на домик |

### ServiceData (дополнительные услуги)

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `slug` | string | `Service.slug` | |
| `name` | string | `Service.name` | |
| `description` | string | `Service.description` | может быть `""` |
| `price` | string \| null | `Service.price` | `"3500.00"`; null = цена не задана |
| `price_type` | string | `Service.price_type` | `fixed`, `per_person`, `per_hour`, `free` |
| `image_key` | string | `Service.image_key` | может быть `""` |
| `image_path` | string | `Service.image_path` | может быть `""` |
| `image_alt` | string | описание подключённого демофайла | `""`, если описание для пути не задано |

### ScenarioData (сценарии отдыха на странице домика)

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `slug` | string | `StayScenario.slug` | |
| `name` | string | `StayScenario.name` | |
| `short_description` | string | `StayScenario.short_description` | может быть `""` |
| `description` | string | `StayScenario.description` | может быть `""` |
| `image_key` | string | `StayScenario.image_key` | может быть `""` |
| `image_path` | string | `StayScenario.image_path` | может быть `""` |

### ScenarioListData (сценарии отдыха на главной, этап 5.2)

Используется только в пропсе `scenarios` главной страницы `/`.
Отличается от `ScenarioData` наличием `id` и вложенными связями.

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `id` | number | `StayScenario.id` | первичный ключ |
| `slug` | string | `StayScenario.slug` | стабильный ключ |
| `name` | string | `StayScenario.name` | |
| `short_description` | string | `StayScenario.short_description` | может быть `""` |
| `description` | string | `StayScenario.description` | может быть `""` |
| `image_key` | string | `StayScenario.image_key` | может быть `""` — использовать заглушку |
| `image_path` | string | `StayScenario.image_path` | может быть `""` |
| `image_alt` | string | описание подключённого демофайла | `""`, если описание для пути не задано |
| `cabins` | CabinCardData[] | `StayScenario.cabins` | **только опубликованные**, по `sort_order, id` |
| `services` | ServiceData[] | `StayScenario.services` | **только опубликованные**, по `sort_order, id` |

Демосценарии используют общие публичные пути обложек домов, кадра Hero и костровой зоны (см. `ASSET_MANIFEST.md`).

### TerritoryPointData (точки карты территории на главной, этап 6.1)

Используется только в пропсе `territory_points` главной страницы `/`.
Координаты — проценты схемы, не геокоординаты и не пиксели.

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `id` | number | `TerritoryPoint.id` | первичный ключ |
| `slug` | string | `TerritoryPoint.slug` | уникальный, стабильный ключ |
| `name` | string | `TerritoryPoint.name` | |
| `point_type` | string | `TerritoryPoint.point_type` | `cabin`, `sauna`, `campfire`, `parking`, `pier`, `other` |
| `short_description` | string | `TerritoryPoint.short_description` | может быть `""` |
| `x_percent` | number | `TerritoryPoint.x_percent` | 0–100, горизонтальная позиция на схеме |
| `y_percent` | number | `TerritoryPoint.y_percent` | 0–100, вертикальная позиция на схеме |
| `asset_key` | string | `TerritoryPoint.asset_key` | ключ ассета или заглушки; может быть `""` |
| `image_path` | string | обложка опубликованного домика, фото опубликованной услуги для бани или фото точки по `asset_key` (костровая зона, парковка, причал) | `""` — заглушка |
| `image_alt` | string | alt обложки, фото услуги или известного ассета точки | `""`, если описания нет |
| `cabin` | TerritoryCabinData \| null | `TerritoryPoint.cabin` | `null`, если связи нет или домик не опубликован |
| `service` | TerritoryServiceData \| null | `TerritoryPoint.service` | `null`, если связи нет или услуга не опубликована |

### TerritoryCabinData (вложенная структура точки территории)

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `slug` | string | `Cabin.slug` | |
| `name` | string | `Cabin.name` | |
| `url` | string | `reverse('cabin_detail')` | `/cabins/<slug>/` — ссылка на страницу домика |

### TerritoryServiceData (вложенная структура точки территории)

| Поле | Тип JSON | Источник | Примечание |
|---|---|---|---|
| `slug` | string | `Service.slug` | |
| `name` | string | `Service.name` | |
| `price` | string \| null | `Service.price` | `"3500.00"`; null = цена не задана |
| `price_type` | string | `Service.price_type` | `fixed`, `per_person`, `per_hour`, `free` |

Серверная согласованность точек (валидируется в `TerritoryPoint.clean()`):
`point_type="cabin"` требует связи с домиком и запрещает услугу;
`point_type="sauna"` требует связи с услугой и запрещает домик;
остальные типы не связываются ни с чем. Координаты ограничены диапазоном
0–100 (`MinValueValidator`/`MaxValueValidator`, проверяются и в Admin).
`image_path` и `image_alt` добавлены без изменения модели и прежних полей.
Ключ `atmosphere-campfire` разрешается только для точки типа `campfire`.
Пустой или недоступный путь сохраняет заглушку; парковка и причал фото не получают.

### GalleryImageData (кадры галереи на главной, этап 7)

| Поле | Тип JSON | Примечание |
|---|---|---|
| `id` | number | Первичный ключ и стабильный ключ списка Vue |
| `title` | string | Название кадра |
| `caption` | string | Подпись в полноэкранном просмотре, может быть `""` |
| `image_key` | string | Уникальный ключ слота, в демоданных указан в `ASSET_MANIFEST.md` |
| `image_path` | string | Локальный путь, например `/media/assets/gallery/lake.webp`; `""` оставляет заглушку без сетевого запроса |
| `alt_text` | string | Описание; если пустое, используется `title` |
| `layout_variant` | string | `wide` (16:9), `portrait` (3:4) или `standard` (4:3) |

Порядок просмотра совпадает с серверным порядком кадров. На главной фотографии
кадрируются по выбранной пропорции; в просмотре фотография показывается целиком.

## Чего в контракте сейчас НЕТ (отдельные этапы)

`PageContent` и объект `SiteSettings` во frontend-пропсы не передаются.
Записи `BookingRequest` доступны только в Django Admin. Точки карты территории
передаются пропсом `territory_points` главной (`TerritoryPointData`,
этап 6.1); интерфейс самой карты — этап 6.2. Сценарии на детальной
отдаются в составе `CabinDetailData.scenarios`; список сценариев главной —
отдельным пропсом `scenarios` (маршрут 0, `ScenarioListData`).

## Компоненты Vue

Страницы загружаются через `import.meta.glob()` в `frontend/main.ts`:

1. `frontend/pages/Cabins/Index.vue` — каталог: карточки, фильтры по
   гостям/удобствам/типу (клиентские на демонаборе), сортировка, состояние
   «ничего не найдено». Пропс: `cabins: CabinCardData[]`.
2. `frontend/pages/Cabins/Show.vue` — страница домика: галерея, описание,
   удобства, вместимость, цена, услуги, сценарии, SEO-поля, кнопка
   «Оставить заявку» (переход к `#booking` с выбором текущего домика).
   Пропс: `cabin: CabinDetailData`.
3. `frontend/pages/Errors/NotFound.vue` — страница 404. Пропс: `slug: string`.

Ограничения: Hero и дизайн/CSS не менять; типы — `interface` в стиле проекта;
ключи пропсов — `snake_case` (см. «Общие правила», п. 2).
