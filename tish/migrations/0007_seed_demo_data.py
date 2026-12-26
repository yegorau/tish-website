"""Первоначальное наполнение новой базы демонстрационными данными «ТИШЬ».

После `migrate` на чистой базе сайт сразу получает полный демонстрационный
контент: настройки бренда, 13 блоков PageContent, 6 домиков с типами,
удобствами и фотографиями, 6 услуг, 4 сценария отдыха, 10 точек территории,
5 кадров галереи и 8 вопросов FAQ.

Защита существующих данных:

- Все записи создаются только через ``get_or_create()`` по естественным
  ключам (slug / asset_key / image_key / question / key). Если запись уже
  существует — включая записи, изменённые владельцем через Admin, — она
  остаётся без изменений: не перезаписываются цены, названия, описания,
  публикация, порядок сортировки и медиаполя.
- M2M-связи (удобства домиков, домики услуг, связи сценариев) выставляются
  только для записей, созданных этим запуском миграции.
- SiteSettings и PageContent создаются только при отсутствии записи с
  нужным ключом — существующие значения никогда не заменяются.
- BookingRequest миграция не создаёт и не изменяет.
- Файлы на диск не копируются и не проверяются: в медиаполя записываются
  только утверждённые относительные пути и ключи из ``tish.demo_data``
  (прецедент — миграция 0006). Отсутствие файла не прерывает миграцию.

Идемпотентность: повторный запуск прямого кода не создаёт дубликатов —
``get_or_create()`` по естественным ключам это исключает.

Обратная миграция — осознанный no-op: по естественному ключу невозможно
достоверно определить, что запись создала именно эта миграция, а не
владелец вручную. Удаление по slug привело бы к потере пользовательских
данным и через CASCADE/SET_NULL затронуло бы зависимые записи. Очистка
демонстрационных данных выполняется вручную через Admin.
"""

from django.db import migrations

from tish.demo_data import (
    AMENITIES,
    CABINS,
    CABIN_IMAGES,
    FAQ,
    GALLERY_IMAGES,
    PAGE_CONTENT,
    SCENARIO_COVER_CABINS,
    SCENARIO_PHOTOS,
    SCENARIOS,
    SERVICE_PHOTOS,
    SERVICES,
    SITE_SETTINGS,
    TERRITORY_POINTS,
)

SITE_SETTINGS_KEY = 'default'


def seed_demo_data(apps, schema_editor) -> None:
    using = schema_editor.connection.alias

    site_settings = apps.get_model('tish', 'SiteSettings')
    page_content = apps.get_model('tish', 'PageContent')
    cabin_type = apps.get_model('tish', 'CabinType')
    amenity = apps.get_model('tish', 'Amenity')
    cabin = apps.get_model('tish', 'Cabin')
    cabin_image = apps.get_model('tish', 'CabinImage')
    service = apps.get_model('tish', 'Service')
    stay_scenario = apps.get_model('tish', 'StayScenario')
    faq_item = apps.get_model('tish', 'FAQItem')
    territory_point = apps.get_model('tish', 'TerritoryPoint')
    gallery_image = apps.get_model('tish', 'GalleryImage')

    def manager(model):
        return model.objects.using(using)

    # --- Бренд и текстовые блоки: только создание, без перезаписи. ---
    manager(site_settings).get_or_create(
        key=SITE_SETTINGS_KEY, defaults=dict(SITE_SETTINGS)
    )
    for item in PAGE_CONTENT:
        manager(page_content).get_or_create(key=item['key'], defaults=dict(item))

    # --- Удобства (10) и типы размещения / домики (6 + 6). ---
    amenities = {}
    for index, item in enumerate(AMENITIES):
        obj, _ = manager(amenity).get_or_create(
            slug=item['slug'],
            defaults={'name': item['name'], 'icon': item['icon'], 'sort_order': index},
        )
        amenities[item['slug']] = obj

    cabins = {}
    for index, item in enumerate(CABINS):
        ctype, _ = manager(cabin_type).get_or_create(
            slug=item['slug'],
            defaults={'name': item['name'], 'sort_order': index},
        )
        obj, created = manager(cabin).get_or_create(
            slug=item['slug'],
            defaults={
                'cabin_type': ctype,
                'name': item['name'],
                'max_guests': item['max_guests'],
                'area_sqm': item['area_sqm'],
                'price_from': item['price_from'],
                'short_description': item['short_description'],
                'description': item['description'],
                'sort_order': index,
                'price_is_demo': True,
            },
        )
        if created:
            obj.amenities.set([amenities[slug] for slug in item['amenities']])
        cabins[item['slug']] = obj

    # --- Фотографии домиков (7, по asset_key). ---
    for index, item in enumerate(CABIN_IMAGES):
        manager(cabin_image).get_or_create(
            asset_key=item['asset_key'],
            defaults={
                'cabin': cabins[item['cabin']],
                'file_path': item['file_path'],
                'alt': item['alt'],
                'category': item['category'],
                'is_cover': item['is_cover'],
                'sort_order': index,
            },
        )

    # --- Услуги (6): медиаслоты — только утверждённые пути из demo_data. ---
    services = {}
    for index, item in enumerate(SERVICES):
        image_key, image_path = SERVICE_PHOTOS[item['slug']]
        obj, created = manager(service).get_or_create(
            slug=item['slug'],
            defaults={
                'name': item['name'],
                'description': item['description'],
                'price': item['price'],
                'price_type': item['price_type'],
                'sort_order': index,
                'image_key': image_key,
                'image_path': image_path,
            },
        )
        if created:
            obj.cabins.set(list(cabins.values()))
        services[item['slug']] = obj

    # --- Сценарии отдыха (4): обложки — из обложек связанных домиков. ---
    scenario_photos = dict(SCENARIO_PHOTOS)
    for slug, (key, cabin_slug) in SCENARIO_COVER_CABINS.items():
        linked_cabin = cabins.get(cabin_slug)
        cover = None
        if linked_cabin is not None:
            cover = (
                manager(cabin_image)
                .filter(
                    cabin=linked_cabin,
                    is_cover=True,
                    cabin__is_published=True,
                    cabin__cabin_type__is_published=True,
                )
                .order_by('sort_order', 'id')
                .first()
            )
        if cover is not None and cover.file_path:
            scenario_photos[slug] = (key, cover.file_path)

    for index, item in enumerate(SCENARIOS):
        image_key, image_path = scenario_photos.get(item['slug'], ('', ''))
        obj, created = manager(stay_scenario).get_or_create(
            slug=item['slug'],
            defaults={
                'name': item['name'],
                'short_description': item['short_description'],
                'description': item['description'],
                'sort_order': index,
                'image_key': image_key,
                'image_path': image_path,
            },
        )
        if created:
            obj.cabins.set([cabins[slug] for slug in item['cabins']])
            obj.services.set([services[slug] for slug in item['services']])

    # --- FAQ (8, по тексту вопроса). ---
    for index, item in enumerate(FAQ):
        manager(faq_item).get_or_create(
            question=item['question'],
            defaults={'answer': item['answer'], 'sort_order': index},
        )

    # --- Территория (10 точек, по slug). ---
    for index, item in enumerate(TERRITORY_POINTS):
        linked_cabin = cabins.get(item['cabin']) if item.get('cabin') else None
        linked_service = services.get(item['service']) if item.get('service') else None
        if linked_service is not None and not linked_service.is_published:
            linked_service = None
        manager(territory_point).get_or_create(
            slug=item['slug'],
            defaults={
                'name': item['name'],
                'point_type': item['point_type'],
                'short_description': item['short_description'],
                'x_percent': item['x_percent'],
                'y_percent': item['y_percent'],
                'cabin': linked_cabin,
                'service': linked_service,
                'asset_key': item.get('asset_key', ''),
                'sort_order': index,
            },
        )

    # --- Галерея (5 кадров, по image_key). ---
    for index, item in enumerate(GALLERY_IMAGES, start=1):
        manager(gallery_image).get_or_create(
            image_key=item['image_key'],
            defaults={
                'title': item['title'],
                'caption': item['caption'],
                'image_path': item['image_path'],
                'alt_text': item['alt_text'],
                'layout_variant': item['layout_variant'],
                'sort_order': index * 10,
            },
        )


def noop_reverse(apps, schema_editor) -> None:
    """Безопасный no-op: данные не удаляются.

    По естественному ключу (slug / asset_key / image_key / question / key)
    нельзя достоверно определить, что запись создала именно эта миграция:
    владелец мог отредактировать её или создать свою с тем же ключом.
    Удаление по совпадению ключа уничтожило бы пользовательские данные,
    а каскады (CabinImage CASCADE, BookingRequest.cabin SET_NULL и т. п.)
    затронули бы связанные записи. Демонстрационные данные при необходимости
    удаляются вручную через Django Admin.
    """


class Migration(migrations.Migration):

    dependencies = [
        ('tish', '0006_seed_page_content'),
    ]

    operations = [
        migrations.RunPython(seed_demo_data, noop_reverse),
    ]
