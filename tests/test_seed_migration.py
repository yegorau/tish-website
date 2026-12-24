"""Тесты data-миграции 0007_seed_demo_data (первоначальное наполнение базы).

Покрывают: полноту начального наполнения, корректность M2M/FK-связей,
идемпотентность, защиту существующих (в том числе изменённых владельцем)
данных, неприкосновенность BookingRequest, устойчивость к отсутствующим
файлам, безопасный no-op reverse и работу на отдельной SQLite-базе.
"""

import atexit
import shutil
import tempfile
from pathlib import Path

import pytest
from django.apps import apps as django_apps
from django.conf import settings as django_settings
from django.db import connection, connections
from django.db.migrations.executor import MigrationExecutor
from django.db.migrations.loader import MigrationLoader
from django.db.migrations.operations import RunPython

from tish import demo_data
from tish.models import (
    Amenity,
    BookingRequest,
    Cabin,
    CabinImage,
    CabinType,
    FAQItem,
    GalleryImage,
    PageContent,
    Service,
    SiteSettings,
    StayScenario,
    TerritoryPoint,
)

MIGRATION_NAME = '0007_seed_demo_data'
SEED_ALIAS = 'seed_migration_test'

# Отдельная SQLite-база для end-to-end прогона мигратора. Псевдоним должен
# существовать в settings на момент валидации маркера django_db, поэтому
# подключаем его при импорте модуля, а не внутри теста.
SEED_DB_DIR = tempfile.mkdtemp(prefix='tish-seed-migration-')
SEED_DB_PATH = Path(SEED_DB_DIR) / 'seed-migration.sqlite3'
django_settings.DATABASES[SEED_ALIAS] = {
    'ENGINE': 'django.db.backends.sqlite3',
    'NAME': str(SEED_DB_PATH),
}
connections.__dict__.pop('settings', None)
atexit.register(shutil.rmtree, SEED_DB_DIR, True)


# Переопределяем autouse-фикстуру очистки из conftest.py: тесты этого
# модуля работают с демоданными миграции и не должны их удалять.
@pytest.fixture(autouse=True)
def _purge_demo_seed():
    return None


class _SchemaEditorShim:
    """Минимальная замена schema editor для прямого вызова RunPython-кода.

    Достаточно атрибута ``connection``: только он используется кодом
    миграции. Настоящий schema editor на SQLite нельзя открывать внутри
    транзакции теста (NotSupportedError), а реальный путь мигратора
    покрыт тестом на отдельной базе.
    """

    def __init__(self, db_connection) -> None:
        self.connection = db_connection

    def __enter__(self):
        return self

    def __exit__(self, *exc_info) -> None:
        return None


def load_seed_operation() -> RunPython:
    loader = MigrationLoader(connection)
    migration = loader.get_migration('tish', MIGRATION_NAME)
    return next(op for op in migration.operations if isinstance(op, RunPython))


def apply_seed(operation: RunPython, reverse: bool = False) -> None:
    code = operation.reverse_code if reverse else operation.code
    code(django_apps, _SchemaEditorShim(connection))


@pytest.fixture
def seed_operation(db) -> RunPython:
    return load_seed_operation()


@pytest.fixture
def seeded(db, seed_operation: RunPython) -> None:
    apply_seed(seed_operation)


# ---------- 1. Чистая база получает все демонстрационные записи ----------


@pytest.mark.django_db
def test_fresh_db_receives_all_demo_records(seeded) -> None:
    assert SiteSettings.objects.get(key='default').name == demo_data.SITE_SETTINGS['name']
    assert set(PageContent.objects.values_list('key', flat=True)) == set(PageContent.KEYS)
    assert set(CabinType.objects.values_list('slug', flat=True)) == {c['slug'] for c in demo_data.CABINS}
    assert set(Cabin.objects.values_list('slug', flat=True)) == {c['slug'] for c in demo_data.CABINS}
    assert set(Amenity.objects.values_list('slug', flat=True)) == {a['slug'] for a in demo_data.AMENITIES}
    assert set(CabinImage.objects.values_list('asset_key', flat=True)) == {
        i['asset_key'] for i in demo_data.CABIN_IMAGES
    }
    assert set(Service.objects.values_list('slug', flat=True)) == {s['slug'] for s in demo_data.SERVICES}
    assert set(StayScenario.objects.values_list('slug', flat=True)) == {s['slug'] for s in demo_data.SCENARIOS}
    assert set(FAQItem.objects.values_list('question', flat=True)) == {f['question'] for f in demo_data.FAQ}
    assert set(TerritoryPoint.objects.values_list('slug', flat=True)) == {
        p['slug'] for p in demo_data.TERRITORY_POINTS
    }
    assert set(GalleryImage.objects.values_list('image_key', flat=True)) == {
        g['image_key'] for g in demo_data.GALLERY_IMAGES
    }


def test_demo_records_match_approved_content(seeded) -> None:
    a_frame = Cabin.objects.get(slug='a-frame')
    assert a_frame.price_from == 7500
    assert a_frame.price_is_demo is True
    assert a_frame.cabin_type.slug == 'a-frame'
    service = Service.objects.get(slug='banya')
    assert service.price == 3500
    assert service.image_path == '/static/images/services/service-banya.png'
    point = TerritoryPoint.objects.get(slug='a-frame')
    assert str(point.x_percent) == '18.00' and str(point.y_percent) == '30.00'
    assert CabinImage.objects.filter(is_cover=True).count() == 6
    gallery = GalleryImage.objects.get(image_key='gallery-lake')
    assert gallery.layout_variant == 'wide'
    assert gallery.image_path == '/static/images/hero/hero-scene-03-lake.webp'


# ---------- 2. Связи M2M и FK ----------


def test_relations_are_created(seeded) -> None:
    for item in demo_data.CABINS:
        cabin = Cabin.objects.get(slug=item['slug'])
        assert set(cabin.amenities.values_list('slug', flat=True)) == set(item['amenities'])

    demo_cabins = set(Cabin.objects.values_list('pk', flat=True))
    for service in Service.objects.all():
        assert set(service.cabins.values_list('pk', flat=True)) == demo_cabins

    for item in demo_data.SCENARIOS:
        scenario = StayScenario.objects.get(slug=item['slug'])
        assert set(scenario.cabins.values_list('slug', flat=True)) == set(item['cabins'])
        assert set(scenario.services.values_list('slug', flat=True)) == set(item['services'])

    for item in demo_data.TERRITORY_POINTS:
        point = TerritoryPoint.objects.get(slug=item['slug'])
        if item.get('cabin'):
            assert point.cabin.slug == item['cabin']
        if item.get('service'):
            assert point.service.slug == item['service']

    sauna = TerritoryPoint.objects.get(slug='sauna')
    assert sauna.point_type == 'sauna' and sauna.service.slug == 'banya'
    for image in CabinImage.objects.filter(is_cover=True):
        assert image.cabin is not None

    for slug, (key, path) in demo_data.SERVICE_PHOTOS.items():
        service = Service.objects.get(slug=slug)
        assert service.image_key == key and service.image_path == path


# ---------- 3. Повторный запуск не создаёт дубликатов ----------


def test_rerun_creates_no_duplicates(seeded, seed_operation) -> None:
    counts = {
        model: model.objects.count()
        for model in (
            SiteSettings,
            PageContent,
            CabinType,
            Cabin,
            Amenity,
            CabinImage,
            Service,
            StayScenario,
            FAQItem,
            TerritoryPoint,
            GalleryImage,
        )
    }
    apply_seed(seed_operation)
    for model, count in counts.items():
        assert model.objects.count() == count
    assert BookingRequest.objects.count() == 0


# ---------- 4–7. Защита существующих данных ----------


def test_existing_records_are_not_overwritten(seeded, seed_operation) -> None:
    cabin = Cabin.objects.get(slug='a-frame')
    Cabin.objects.filter(pk=cabin.pk).update(
        name='Кастомное имя', price_from=123456, is_published=False
    )
    Amenity.objects.filter(slug='wifi').update(name='Кастомное удобство')
    Service.objects.filter(slug='chan').update(price=1, is_published=False)
    SiteSettings.objects.filter(key='default').update(phone='+1 000', name='Свой бренд')
    PageContent.objects.filter(key='hero').update(title='Свой заголовок')
    booking = BookingRequest.objects.create(
        name='Иван', phone='+7 111', cabin=cabin, guests=2, consent=True
    )

    apply_seed(seed_operation)

    cabin.refresh_from_db()
    assert cabin.name == 'Кастомное имя'
    assert cabin.price_from == 123456
    assert cabin.is_published is False
    assert Amenity.objects.get(slug='wifi').name == 'Кастомное удобство'
    chan = Service.objects.get(slug='chan')
    assert chan.price == 1 and chan.is_published is False
    settings_obj = SiteSettings.objects.get(key='default')
    assert settings_obj.phone == '+1 000' and settings_obj.name == 'Свой бренд'
    assert PageContent.objects.get(key='hero').title == 'Свой заголовок'
    # Заявка не изменена и сохраняет связь с домиком.
    booking.refresh_from_db()
    assert booking.cabin_id == cabin.pk and booking.status == 'new'
    assert BookingRequest.objects.count() == 1


def test_owner_changes_to_relations_are_kept(seeded, seed_operation) -> None:
    cabin = Cabin.objects.get(slug='a-frame')
    cabin.amenities.clear()
    service = Service.objects.get(slug='banya')
    service.cabins.remove(cabin)

    apply_seed(seed_operation)

    assert cabin.amenities.count() == 0
    assert cabin not in service.cabins.all()


# ---------- 8. Отсутствие необязательного файла не ломает миграцию ----------


def test_missing_media_file_does_not_break_migration(seeded, settings) -> None:
    interior = CabinImage.objects.get(asset_key='cabin-a-frame-interior')
    reserved_path = interior.file_path.removeprefix('media/')
    assert not (settings.MEDIA_ROOT / reserved_path).exists()
    assert interior.file_path == 'media/assets/cabins/a-frame/interior-01.webp'


# ---------- 9. Обратная миграция не уничтожает пользовательские данные ----------


def test_reverse_is_safe_noop(seeded, seed_operation) -> None:
    cabin = Cabin.objects.get(slug='a-frame')
    Cabin.objects.filter(pk=cabin.pk).update(name='Имя после reverse')
    counts = {model: model.objects.count() for model in (Cabin, Service, FAQItem, GalleryImage)}

    apply_seed(seed_operation, reverse=True)

    assert Cabin.objects.get(pk=cabin.pk).name == 'Имя после reverse'
    for model, count in counts.items():
        assert model.objects.count() == count
    assert BookingRequest.objects.count() == 0


# ---------- 10. Миграция работает на отдельной SQLite-базе ----------


@pytest.mark.django_db(transaction=True, databases=['default', SEED_ALIAS])
def test_migrate_on_separate_sqlite_database() -> None:
    # Чистый файл: прогон мигратора 0001 → 0007 с нуля.
    SEED_DB_PATH.unlink(missing_ok=True)
    executor = MigrationExecutor(connections[SEED_ALIAS])
    executor.migrate([('tish', MIGRATION_NAME)])

    def count(table: str) -> int:
        with connections[SEED_ALIAS].cursor() as cursor:
            cursor.execute(f'SELECT COUNT(*) FROM {table}')
            return cursor.fetchone()[0]

    assert count('tish_sitesettings') == 1
    assert count('tish_pagecontent') == len(PageContent.KEYS)
    assert count('tish_cabintype') == 6
    assert count('tish_cabin') == 6
    assert count('tish_amenity') == 10
    assert count('tish_cabinimage') == 7
    assert count('tish_service') == 6
    assert count('tish_stayscenario') == 4
    assert count('tish_faqitem') == 8
    assert count('tish_territorypoint') == 10
    assert count('tish_galleryimage') == 5
    assert count('tish_bookingrequest') == 0
    # M2M-связи.
    assert count('tish_cabin_amenities') == sum(len(c['amenities']) for c in demo_data.CABINS)
    assert count('tish_service_cabins') == 6 * len(demo_data.SERVICES)
    assert count('tish_stayscenario_cabins') == sum(len(s['cabins']) for s in demo_data.SCENARIOS)
    assert count('tish_stayscenario_services') == sum(len(s['services']) for s in demo_data.SCENARIOS)
    # Связи территории.
    with connections[SEED_ALIAS].cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) FROM tish_territorypoint WHERE point_type = 'cabin' AND cabin_id IS NULL"
        )
        assert cursor.fetchone()[0] == 0
        cursor.execute("SELECT service_id IS NULL FROM tish_territorypoint WHERE slug = 'sauna'")
        assert cursor.fetchone()[0] == 0
