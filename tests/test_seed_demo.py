import pytest
from django.core.management import call_command

from tish.models import (
    Amenity,
    Cabin,
    CabinImage,
    CabinType,
    FAQItem,
    Service,
    SiteSettings,
    StayScenario,
    TerritoryPoint,
)


@pytest.fixture
def seeded(db):
    call_command('seed_demo')
    return {
        'cabins': Cabin.objects.count(),
        'cabin_types': CabinType.objects.count(),
        'amenities': Amenity.objects.count(),
        'images': CabinImage.objects.count(),
        'services': Service.objects.count(),
        'scenarios': StayScenario.objects.count(),
        'faq': FAQItem.objects.count(),
        'settings': SiteSettings.objects.count(),
        'territory_points': TerritoryPoint.objects.count(),
    }


def test_seed_creates_demo_content(seeded):
    assert seeded['cabins'] == 6
    assert seeded['cabin_types'] == 6
    assert seeded['amenities'] == 10
    assert seeded['images'] == 7
    assert seeded['services'] == 6
    assert seeded['scenarios'] == 4
    assert seeded['faq'] == 8
    assert seeded['settings'] == 1
    assert seeded['territory_points'] == 10


def test_seed_is_idempotent(seeded):
    call_command('seed_demo')
    assert Cabin.objects.count() == seeded['cabins']
    assert CabinType.objects.count() == seeded['cabin_types']
    assert Amenity.objects.count() == seeded['amenities']
    assert CabinImage.objects.count() == seeded['images']
    assert Service.objects.count() == seeded['services']
    assert StayScenario.objects.count() == seeded['scenarios']
    assert FAQItem.objects.count() == seeded['faq']
    assert SiteSettings.objects.count() == seeded['settings']
    assert TerritoryPoint.objects.count() == seeded['territory_points']


def test_seed_updates_existing_records(seeded):
    cabin = Cabin.objects.get(slug='a-frame')
    cabin.name = 'Изменено вручную'
    cabin.save()
    call_command('seed_demo')
    cabin.refresh_from_db()
    assert cabin.name == 'А-фрейм'


def test_seed_cabin_fields(seeded):
    cabin = Cabin.objects.get(slug='family-lodge')
    assert cabin.name == 'Семейный лодж'
    assert cabin.max_guests == 6
    assert cabin.price_is_demo is True
    assert cabin.amenities.exists()


def test_seed_relations(seeded):
    scenario = StayScenario.objects.get(slug='for-two')
    assert scenario.cabins.filter(slug='a-frame').exists()
    assert scenario.services.filter(slug='chan').exists()


def test_seed_cover_paths(seeded):
    cover = CabinImage.objects.get(asset_key='cabin-lake-house-cover')
    assert cover.is_cover is True
    assert cover.file_path == 'media/assets/cabins/lake-house/cover.webp'
    assert cover.alt


def test_seed_settings(seeded):
    settings = SiteSettings.get_solo()
    assert settings.name == 'ТИШЬ'
