import pytest
from django.core.management import call_command

from tish.models import (
    Amenity,
    Cabin,
    CabinImage,
    CabinType,
    FAQItem,
    GalleryImage,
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
    assert cover.file_path == '/static/images/cabins/cabin-lake-house-cover.png'
    assert cover.alt


def test_site_media_only_fills_existing_demo_slots(seeded, tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    Service.objects.filter(slug='banya').update(
        name='Своя баня', price='3900.00', image_key='spa-cover', image_path='media/assets/services/spa-cover.webp',
    )
    breakfast_path = 'assets/services/breakfast.webp'
    breakfast_file = tmp_path / breakfast_path
    breakfast_file.parent.mkdir(parents=True)
    breakfast_file.touch()
    Service.objects.filter(slug='breakfast').update(image_path=f'/media/{breakfast_path}')
    Service.objects.filter(slug='chan').update(image_key='custom-chan', image_path='/media/chan.png')
    Service.objects.filter(slug='late-checkout').delete()
    StayScenario.objects.filter(slug='for-two').update(image_path='')
    StayScenario.objects.filter(slug='company').update(image_path='/media/company.png')
    StayScenario.objects.filter(slug='quiet-day').update(image_path='', is_published=False)
    CabinImage.objects.filter(asset_key='cabin-lake-house-cover').update(file_path='/media/cover.png')
    GalleryImage.objects.filter(image_key='gallery-lake').update(image_path='', caption='Своя подпись')
    GalleryImage.objects.filter(image_key='gallery-evening').delete()
    TerritoryPoint.objects.filter(slug='campfire').update(asset_key='custom-campfire')

    for _ in range(2):
        call_command('seed_demo', '--site-media-only')

    banya = Service.objects.get(slug='banya')
    assert (banya.name, str(banya.price), banya.image_path) == (
        'Своя баня', '3900.00', '/static/images/services/service-banya.png',
    )
    assert Service.objects.get(slug='breakfast').image_path == f'/media/{breakfast_path}'
    assert not Service.objects.filter(slug='late-checkout').exists()
    assert StayScenario.objects.get(slug='for-two').image_path == '/media/cover.png'
    assert StayScenario.objects.get(slug='quiet-day').image_path == ''
    lake = GalleryImage.objects.get(image_key='gallery-lake')
    assert (lake.caption, lake.image_path) == ('Своя подпись', '/static/images/hero/hero-scene-03-lake.webp')
    assert not GalleryImage.objects.filter(image_key='gallery-evening').exists()

    call_command('seed_demo')
    chan = Service.objects.get(slug='chan')
    assert (chan.image_key, chan.image_path) == ('custom-chan', '/media/chan.png')
    assert StayScenario.objects.get(slug='company').image_path == '/media/company.png'
    assert CabinImage.objects.get(asset_key='cabin-lake-house-cover').file_path == '/media/cover.png'
    assert TerritoryPoint.objects.get(slug='campfire').asset_key == 'custom-campfire'


def test_seed_settings(seeded):
    settings = SiteSettings.get_solo()
    assert settings.name == 'ТИШЬ'
