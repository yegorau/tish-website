"""Тесты модели TerritoryPoint, сериализации и пропса territory_points (этап 6.1)."""

import pytest
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError

from tish.models import Cabin, CabinType, Service, TerritoryPoint
from tish.serializers import serialize_territory_point


@pytest.fixture
def cabin(db):
    cabin_type = CabinType.objects.create(name='А-фрейм', slug='a-frame')
    return Cabin.objects.create(
        cabin_type=cabin_type, name='А-фрейм', slug='a-frame', max_guests=2
    )


@pytest.fixture
def service(db):
    return Service.objects.create(name='Баня', slug='banya', price='3500.00')


@pytest.fixture
def cabin_point(db, cabin):
    return TerritoryPoint.objects.create(
        slug='a-frame',
        name='А-фрейм',
        point_type='cabin',
        x_percent='18.00',
        y_percent='30.00',
        cabin=cabin,
    )


@pytest.fixture
def sauna_point(db, service):
    return TerritoryPoint.objects.create(
        slug='sauna',
        name='Баня',
        point_type='sauna',
        x_percent='55.00',
        y_percent='60.00',
        service=service,
    )


def inertia_get(client, url):
    """GET с заголовком X-Inertia: ответ — чистый JSON страницы."""
    response = client.get(url, HTTP_X_INERTIA='true')
    assert response.headers['Content-Type'] == 'application/json'
    return response


def index_props(client):
    return inertia_get(client, '/').json()['props']


# ---------- Модель и валидация ----------


def test_point_slug_unique(db, cabin_point):
    with pytest.raises(IntegrityError):
        TerritoryPoint.objects.create(
            slug='a-frame', name='Дубликат', x_percent='10.00', y_percent='10.00'
        )


@pytest.mark.parametrize('field', ['x_percent', 'y_percent'])
@pytest.mark.parametrize('value', ['-0.01', '100.01'])
def test_coordinates_out_of_range_rejected(db, field, value):
    point = TerritoryPoint(slug='p', name='Точка', x_percent='50.00', y_percent='50.00')
    setattr(point, field, value)
    with pytest.raises(ValidationError):
        point.full_clean()


@pytest.mark.parametrize('value', ['0.00', '50.50', '100.00'])
def test_coordinates_in_range_accepted(db, value):
    point = TerritoryPoint(
        slug='p', name='Точка', x_percent=value, y_percent=value
    )
    point.full_clean()


def test_cabin_point_requires_cabin(db, cabin):
    point = TerritoryPoint(
        slug='p', name='Точка', point_type='cabin', x_percent='50.00', y_percent='50.00'
    )
    with pytest.raises(ValidationError):
        point.full_clean()
    point.cabin = cabin
    point.full_clean()


def test_cabin_point_rejects_service(db, cabin, service):
    point = TerritoryPoint(
        slug='p',
        name='Точка',
        point_type='cabin',
        x_percent='50.00',
        y_percent='50.00',
        cabin=cabin,
        service=service,
    )
    with pytest.raises(ValidationError):
        point.full_clean()


def test_sauna_point_requires_service(db, service):
    point = TerritoryPoint(
        slug='p', name='Точка', point_type='sauna', x_percent='50.00', y_percent='50.00'
    )
    with pytest.raises(ValidationError):
        point.full_clean()
    point.service = service
    point.full_clean()


def test_plain_point_rejects_any_link(db, cabin, service):
    for link in ({'cabin': cabin}, {'service': service}):
        point = TerritoryPoint(
            slug='p',
            name='Костровая зона',
            point_type='campfire',
            x_percent='50.00',
            y_percent='50.00',
            **link,
        )
        with pytest.raises(ValidationError):
            point.full_clean()


# ---------- Пропс territory_points главной ----------


def test_index_territory_points_empty_by_default(client, db):
    page = inertia_get(client, '/').json()
    assert page['component'] == 'Index'
    assert page['props']['territory_points'] == []


def test_index_point_fields(client, cabin_point):
    points = index_props(client)['territory_points']
    assert len(points) == 1
    data = points[0]
    assert data['id'] == cabin_point.pk
    assert data['slug'] == 'a-frame'
    assert data['name'] == 'А-фрейм'
    assert data['point_type'] == 'cabin'
    assert data['short_description'] == ''
    assert data['x_percent'] == 18.0
    assert data['y_percent'] == 30.0
    assert data['asset_key'] == ''
    assert data['image_path'] == data['image_alt'] == ''
    assert data['cabin'] == {
        'slug': 'a-frame',
        'name': 'А-фрейм',
        'url': '/cabins/a-frame/',
    }
    assert data['service'] is None


def test_index_sauna_point_has_service(client, sauna_point):
    data = index_props(client)['territory_points'][0]
    assert data['point_type'] == 'sauna'
    assert data['cabin'] is None
    assert data['service'] == {
        'slug': 'banya',
        'name': 'Баня',
        'price': '3500.00',
        'price_type': 'fixed',
    }


def test_index_excludes_unpublished_point(client, cabin_point):
    cabin_point.is_published = False
    cabin_point.save()
    assert index_props(client)['territory_points'] == []


def test_index_point_hides_unpublished_cabin(client, cabin_point, cabin):
    cabin.is_published = False
    cabin.save()
    data = index_props(client)['territory_points'][0]
    assert data['cabin'] is None
    assert data['image_path'] == data['image_alt'] == ''


def test_index_point_hides_unpublished_service(client, sauna_point, service):
    service.image_path = '/media/sauna.png'
    service.is_published = False
    service.save()
    data = index_props(client)['territory_points'][0]
    assert data['service'] is None
    assert data['image_path'] == data['image_alt'] == ''


def test_index_points_sorted_by_sort_order(client, db):
    TerritoryPoint.objects.create(
        slug='second', name='Вторая', x_percent='10.00', y_percent='10.00',
        sort_order=5,
    )
    TerritoryPoint.objects.create(
        slug='first', name='Первая', x_percent='20.00', y_percent='20.00',
        sort_order=0,
    )
    slugs = [p['slug'] for p in index_props(client)['territory_points']]
    assert slugs == ['first', 'second']


def test_index_keeps_existing_props(client, cabin_point, cabin):
    props = index_props(client)
    assert props['name'] == 'Tish'
    assert [c['slug'] for c in props['cabins']] == ['a-frame']
    assert props['scenarios'] == []
    assert props['services'] == []


# ---------- Демоданные ----------


def test_index_receives_seeded_territory_points(db, client):
    """После seed_demo главная отдаёт ровно десять опубликованных точек."""
    call_command('seed_demo')
    points = index_props(client)['territory_points']
    assert len(points) == 10
    assert TerritoryPoint.objects.published().count() == 10
    slugs = [p['slug'] for p in points]
    assert slugs == [
        'a-frame', 'barnhouse', 'panorama', 'family-lodge', 'forest-cube',
        'lake-house', 'sauna', 'campfire', 'parking', 'pier',
    ]
    by_slug = {p['slug']: p for p in points}
    for slug in ['a-frame', 'barnhouse', 'panorama', 'family-lodge',
                 'forest-cube', 'lake-house']:
        point = by_slug[slug]
        assert point['point_type'] == 'cabin'
        assert point['cabin'] is not None
        assert point['cabin']['slug'] == slug
        assert point['cabin']['url'] == f'/cabins/{slug}/'
        assert point['service'] is None
        assert point['image_path'] == f'/static/images/cabins/cabin-{slug}-cover.png'
        assert point['image_alt']
    sauna = by_slug['sauna']
    assert sauna['point_type'] == 'sauna'
    assert sauna['service'] is not None
    assert sauna['service']['slug'] == 'banya'
    assert sauna['cabin'] is None
    assert sauna['image_path'] == '/static/images/services/service-banya.png'
    assert sauna['image_alt']
    assert by_slug['campfire']['image_path'] == '/static/images/atmosphere/atmosphere-campfire.png'
    assert by_slug['campfire']['image_alt']
    assert by_slug['parking']['image_path'] == '/static/images/territory/territory-parking.webp'
    assert by_slug['parking']['image_alt']
    assert by_slug['pier']['image_path'] == '/static/images/territory/territory-pier.webp'
    assert by_slug['pier']['image_alt']
    for slug in ['campfire', 'parking', 'pier']:
        assert by_slug[slug]['point_type'] == slug
        assert by_slug[slug]['cabin'] is None
        assert by_slug[slug]['service'] is None
    for point in points:
        assert 0 <= point['x_percent'] <= 100
        assert 0 <= point['y_percent'] <= 100


def test_seeded_points_survive_unpublished_cabin(db, client):
    """Неопубликованный демодомик исчезает из точки, но точка остаётся."""
    call_command('seed_demo')
    cabin = Cabin.objects.get(slug='a-frame')
    cabin.is_published = False
    cabin.save()
    points = index_props(client)['territory_points']
    assert len(points) == 10
    point = next(p for p in points if p['slug'] == 'a-frame')
    assert point['cabin'] is None
    assert point['image_path'] == point['image_alt'] == ''


# ---------- Сериализация (unit) ----------


def test_serialize_territory_point_matches_contract(cabin_point, sauna_point):
    data = serialize_territory_point(cabin_point)
    assert data.id == cabin_point.pk
    assert data.slug == 'a-frame'
    assert data.point_type == 'cabin'
    assert data.x_percent == 18.0
    assert data.y_percent == 30.0
    assert data.cabin is not None and data.cabin.slug == 'a-frame'
    assert data.service is None

    data = serialize_territory_point(sauna_point)
    assert data.point_type == 'sauna'
    assert data.cabin is None
    assert data.service is not None and data.service.slug == 'banya'
