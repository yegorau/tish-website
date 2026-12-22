import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from tish.models import (
    Amenity,
    Cabin,
    CabinImage,
    CabinType,
    FAQItem,
    Service,
    SiteSettings,
    StayScenario,
)


@pytest.fixture
def cabin_type(db):
    return CabinType.objects.create(name='А-фрейм', slug='a-frame')


@pytest.fixture
def cabin(db, cabin_type):
    return Cabin.objects.create(
        cabin_type=cabin_type,
        name='А-фрейм',
        slug='a-frame',
        max_guests=2,
        price_from='7500.00',
    )


def test_cabin_str(cabin):
    assert str(cabin) == 'А-фрейм'


def test_cabin_slug_unique(cabin):
    with pytest.raises(IntegrityError):
        Cabin.objects.create(
            cabin_type=cabin.cabin_type, name='Дубликат', slug='a-frame', max_guests=2
        )


def test_publishable_manager_filters_unpublished(cabin):
    cabin.is_published = False
    cabin.save()
    assert list(Cabin.objects.published()) == []


def test_cabin_ordering_by_sort_order(db, cabin_type):
    Cabin.objects.create(
        cabin_type=cabin_type, name='Первый', slug='first', max_guests=2, sort_order=1
    )
    Cabin.objects.create(
        cabin_type=cabin_type, name='Нулевой', slug='zero', max_guests=2, sort_order=0
    )
    names = list(Cabin.objects.values_list('name', flat=True))
    assert names == ['Нулевой', 'Первый']


def test_amenity_str_and_slug_unique(db):
    amenity = Amenity.objects.create(name='Wi-Fi', slug='wifi', icon='wifi')
    assert str(amenity) == 'Wi-Fi'
    with pytest.raises(IntegrityError):
        Amenity.objects.create(name='Другой', slug='wifi')


def test_cabin_amenities_m2m(cabin):
    wifi = Amenity.objects.create(name='Wi-Fi', slug='wifi', icon='wifi')
    cabin.amenities.add(wifi)
    assert list(cabin.amenities.all()) == [wifi]
    assert list(wifi.cabins.all()) == [cabin]


def test_cabin_cover(cabin):
    cover = CabinImage.objects.create(
        cabin=cabin, asset_key='cabin-a-frame-cover', is_cover=True
    )
    CabinImage.objects.create(cabin=cabin, asset_key='cabin-a-frame-interior')
    assert cabin.cover == cover


def test_cabin_image_single_cover_per_cabin(cabin):
    CabinImage.objects.create(cabin=cabin, asset_key='cabin-a-frame-cover', is_cover=True)
    second = CabinImage(cabin=cabin, asset_key='cabin-a-frame-interior', is_cover=True)
    with pytest.raises(ValidationError):
        second.clean()


def test_cabin_image_asset_key_unique(cabin):
    CabinImage.objects.create(cabin=cabin, asset_key='cabin-a-frame-cover')
    with pytest.raises(IntegrityError):
        CabinImage.objects.create(cabin=cabin, asset_key='cabin-a-frame-cover')


def test_service_str_and_price_type_default(db):
    service = Service.objects.create(name='Баня', slug='banya')
    assert str(service) == 'Баня'
    assert service.price_type == 'fixed'


def test_scenario_relations(cabin):
    service = Service.objects.create(name='Чан', slug='chan')
    scenario = StayScenario.objects.create(name='Вдвоём', slug='for-two')
    scenario.cabins.add(cabin)
    scenario.services.add(service)
    assert list(cabin.scenarios.all()) == [scenario]
    assert list(service.scenarios.all()) == [scenario]


def test_faq_str(db):
    faq = FAQItem.objects.create(question='Во сколько заезд?', answer='С 15:00.')
    assert str(faq) == 'Во сколько заезд?'


def test_site_settings_singleton(db):
    settings = SiteSettings.get_solo()
    assert settings.pk == 1
    settings.name = 'ТИШЬ'
    settings.save()
    again = SiteSettings.get_solo()
    assert again.pk == settings.pk
    assert SiteSettings.objects.count() == 1
    assert again.name == 'ТИШЬ'
