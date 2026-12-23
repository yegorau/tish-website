"""Тесты маршрутов и сериализации каталога домиков (этап 2.1)."""

import pytest
from django.core.management import call_command

from tish.models import (
    Amenity,
    Cabin,
    CabinImage,
    CabinType,
    Service,
    StayScenario,
)
from tish.serializers import serialize_cabin_card, serialize_cabin_detail


@pytest.fixture
def cabin_type(db):
    return CabinType.objects.create(name='А-фрейм', slug='a-frame')


@pytest.fixture
def cabin(db, cabin_type):
    return Cabin.objects.create(
        cabin_type=cabin_type,
        name='А-фрейм',
        slug='a-frame',
        short_description='Треугольный дом с панорамным окном.',
        description='Двухэтажный дом треугольной формы.',
        max_guests=2,
        area_sqm=32,
        price_from='7500.00',
    )


@pytest.fixture
def amenity(db):
    return Amenity.objects.create(name='Wi-Fi', slug='wifi', icon='wifi')


@pytest.fixture
def hidden_amenity(db):
    return Amenity.objects.create(
        name='Скрытое удобство', slug='hidden-amenity', icon='view', is_published=False
    )


@pytest.fixture
def cover_image(db, cabin):
    return CabinImage.objects.create(
        cabin=cabin,
        asset_key='cabin-a-frame-cover',
        file_path='media/assets/cabins/a-frame/cover.webp',
        alt='Домик А-фрейм',
        category='exterior',
        is_cover=True,
        sort_order=0,
    )


@pytest.fixture
def interior_image(db, cabin):
    return CabinImage.objects.create(
        cabin=cabin,
        asset_key='cabin-a-frame-interior',
        file_path='media/assets/cabins/a-frame/interior-01.webp',
        alt='Интерьер',
        category='interior',
        is_cover=False,
        sort_order=1,
    )


@pytest.fixture
def service(db, cabin):
    service = Service.objects.create(
        name='Баня',
        slug='banya',
        description='Уличная баня на дровах.',
        price='3500.00',
        price_type='fixed',
    )
    service.cabins.add(cabin)
    return service


@pytest.fixture
def hidden_service(db, cabin):
    service = Service.objects.create(
        name='Скрытая услуга', slug='hidden-service', is_published=False
    )
    service.cabins.add(cabin)
    return service


@pytest.fixture
def scenario(db, cabin):
    scenario = StayScenario.objects.create(
        name='Вдвоём у озера',
        slug='for-two',
        short_description='Тихий уикенд для двоих.',
        description='Маршрут на два дня.',
    )
    scenario.cabins.add(cabin)
    return scenario


def inertia_get(client, url):
    """GET с заголовком X-Inertia: ответ — чистый JSON страницы."""
    response = client.get(url, HTTP_X_INERTIA='true')
    assert response.headers['Content-Type'] == 'application/json'
    return response


# ---------- Каталог /cabins/ ----------


def test_cabins_page_renders_first_load(client, cabin):
    response = client.get('/cabins/')
    assert response.status_code == 200
    assert b'data-page' in response.content


def test_cabins_component_and_props(client, cabin):
    page = inertia_get(client, '/cabins/').json()
    assert page['component'] == 'Cabins/Index'
    cards = page['props']['cabins']
    assert len(cards) == 1
    card = cards[0]
    assert card['slug'] == 'a-frame'
    assert card['name'] == 'А-фрейм'
    assert card['url'] == '/cabins/a-frame/'
    assert card['max_guests'] == 2
    assert card['area_sqm'] == 32
    assert card['price_from'] == '7500.00'
    assert card['price_is_demo'] is True
    assert card['cabin_type'] == {'slug': 'a-frame', 'name': 'А-фрейм'}
    assert card['short_description'] == 'Треугольный дом с панорамным окном.'


def test_cabins_excludes_unpublished(client, cabin):
    cabin.is_published = False
    cabin.save()
    page = inertia_get(client, '/cabins/').json()
    assert page['props']['cabins'] == []


def test_cabins_card_amenities_only_published(
    client, cabin, amenity, hidden_amenity
):
    cabin.amenities.add(amenity, hidden_amenity)
    card = inertia_get(client, '/cabins/').json()['props']['cabins'][0]
    assert card['amenities'] == [{'slug': 'wifi', 'name': 'Wi-Fi', 'icon': 'wifi'}]


def test_cabins_card_cover(client, cabin, cover_image, interior_image):
    card = inertia_get(client, '/cabins/').json()['props']['cabins'][0]
    assert card['cover'] == {
        'asset_key': 'cabin-a-frame-cover',
        'file_path': 'media/assets/cabins/a-frame/cover.webp',
        'alt': 'Домик А-фрейм',
        'category': 'exterior',
        'is_cover': True,
    }


def test_cabins_card_cover_null_without_cover(client, cabin):
    card = inertia_get(client, '/cabins/').json()['props']['cabins'][0]
    assert card['cover'] is None


def test_cabins_card_price_null(client, cabin_type):
    Cabin.objects.create(cabin_type=cabin_type, name='Без цены', slug='no-price', max_guests=2)
    cards = inertia_get(client, '/cabins/').json()['props']['cabins']
    card = next(c for c in cards if c['slug'] == 'no-price')
    assert card['price_from'] is None


# ---------- Страница домика /cabins/<slug>/ ----------


def test_cabin_detail_renders(client, cabin):
    response = client.get('/cabins/a-frame/')
    assert response.status_code == 200


def test_cabin_detail_component_and_props(
    client, cabin, amenity, cover_image, interior_image, service, scenario
):
    page = inertia_get(client, '/cabins/a-frame/').json()
    assert page['component'] == 'Cabins/Show'
    data = page['props']['cabin']
    assert data['slug'] == 'a-frame'
    assert data['description'] == 'Двухэтажный дом треугольной формы.'
    assert data['meta_title'] == ''
    assert data['meta_description'] == ''
    assert [img['asset_key'] for img in data['images']] == [
        'cabin-a-frame-cover',
        'cabin-a-frame-interior',
    ]
    assert data['images'][1]['is_cover'] is False
    assert data['services'] == [
        {
            'slug': 'banya',
            'name': 'Баня',
            'description': 'Уличная баня на дровах.',
            'price': '3500.00',
            'price_type': 'fixed',
            'image_key': '',
            'image_path': '',
            'image_alt': '',
        }
    ]
    assert data['scenarios'] == [
        {
            'slug': 'for-two',
            'name': 'Вдвоём у озера',
            'short_description': 'Тихий уикенд для двоих.',
            'description': 'Маршрут на два дня.',
            'image_key': '',
            'image_path': '',
        }
    ]


def test_cabin_detail_excludes_hidden_relations(
    client, cabin, hidden_amenity, hidden_service
):
    cabin.amenities.add(hidden_amenity)
    data = inertia_get(client, '/cabins/a-frame/').json()['props']['cabin']
    assert data['amenities'] == []
    assert data['services'] == []


def test_cabin_detail_unknown_slug_returns_404(client, cabin):
    response = client.get('/cabins/unknown-slug/')
    assert response.status_code == 404


def test_cabin_detail_unknown_slug_inertia_component(client, db):
    page = inertia_get(client, '/cabins/unknown-slug/').json()
    assert page['component'] == 'Errors/NotFound'
    assert page['props']['slug'] == 'unknown-slug'
    assert set(page['props']) == {'slug', 'site_settings', 'page_content', 'page_meta'}


def test_cabin_detail_unpublished_slug_returns_404(client, cabin):
    cabin.is_published = False
    cabin.save()
    response = client.get('/cabins/a-frame/')
    assert response.status_code == 404


# ---------- Сериализация (unit) ----------


def test_serialize_cabin_card_matches_contract(
    cabin, amenity, hidden_amenity, cover_image
):
    cabin.amenities.add(amenity, hidden_amenity)
    card = serialize_cabin_card(cabin)
    payload = {
        'slug': card.slug,
        'name': card.name,
        'short_description': card.short_description,
        'max_guests': card.max_guests,
        'area_sqm': card.area_sqm,
        'price_from': card.price_from,
        'price_is_demo': card.price_is_demo,
        'url': card.url,
        'cabin_type': {'slug': card.cabin_type.slug, 'name': card.cabin_type.name},
        'cover': None if card.cover is None else card.cover.asset_key,
        'amenities': [a.slug for a in card.amenities],
    }
    assert payload == {
        'slug': 'a-frame',
        'name': 'А-фрейм',
        'short_description': 'Треугольный дом с панорамным окном.',
        'max_guests': 2,
        'area_sqm': 32,
        'price_from': '7500.00',
        'price_is_demo': True,
        'url': '/cabins/a-frame/',
        'cabin_type': {'slug': 'a-frame', 'name': 'А-фрейм'},
        'cover': 'cabin-a-frame-cover',
        'amenities': ['wifi'],
    }


def test_serialize_cabin_detail_matches_contract(
    cabin, amenity, service, hidden_service, scenario, cover_image, interior_image
):
    cabin.amenities.add(amenity)
    data = serialize_cabin_detail(cabin)
    assert data.description == 'Двухэтажный дом треугольной формы.'
    assert len(data.images) == 2
    assert [s.slug for s in data.services] == ['banya']
    assert [s.slug for s in data.scenarios] == ['for-two']


# ---------- Регрессия существующего маршрута ----------


def test_index_page_still_renders(client, db):
    response = client.get('/')
    assert response.status_code == 200


# ---------- Главная страница /: колесо выбора домиков ----------


def test_index_receives_seeded_cabins(db, client):
    """После seed_demo главная отдаёт все шесть демодомиков в props.cabins."""
    call_command('seed_demo')
    page = inertia_get(client, '/').json()
    assert page['component'] == 'Index'
    cabins = page['props']['cabins']
    assert len(cabins) == 6
    assert Cabin.objects.published().count() == 6
    slugs = {cabin['slug'] for cabin in cabins}
    assert slugs == set(Cabin.objects.published().values_list('slug', flat=True))
    for cabin in cabins:
        assert cabin['url'] == f"/cabins/{cabin['slug']}/"
        assert cabin['price_is_demo'] is True
