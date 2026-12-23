"""Тесты передачи дополнительных услуг на главную страницу (этап 5.3)."""

import pytest
from django.core.management import call_command

from tish.models import Service
from tish.serializers import serialize_service


@pytest.fixture
def service(db):
    return Service.objects.create(
        name='Баня',
        slug='banya',
        description='Уличная баня на дровах.',
        price='3500.00',
        price_type='fixed',
        image_key='spa-cover',
        image_path='media/assets/services/spa-cover.webp',
    )


def inertia_get(client, url):
    """GET с заголовком X-Inertia: ответ — чистый JSON страницы."""
    response = client.get(url, HTTP_X_INERTIA='true')
    assert response.headers['Content-Type'] == 'application/json'
    return response


def index_props(client):
    return inertia_get(client, '/').json()['props']


# ---------- Структура пропса services ----------


def test_index_services_component_level(client, db):
    page = inertia_get(client, '/').json()
    assert page['component'] == 'Index'
    assert page['props']['services'] == []


def test_index_service_fields(client, service):
    services = index_props(client)['services']
    assert len(services) == 1
    assert services[0] == {
        'slug': 'banya',
        'name': 'Баня',
        'description': 'Уличная баня на дровах.',
        'price': '3500.00',
        'price_type': 'fixed',
        'image_key': 'spa-cover',
        'image_path': 'media/assets/services/spa-cover.webp',
        'image_alt': '',
    }


def test_index_service_price_null(client, db):
    Service.objects.create(name='Поздний выезд', slug='late-checkout', price=None)
    data = index_props(client)['services'][0]
    assert data['price'] is None
    assert data['price_type'] == 'fixed'


def test_index_service_price_free(client, db):
    Service.objects.create(
        name='Костровая зона', slug='campfire', price=None, price_type='free'
    )
    data = index_props(client)['services'][0]
    assert data['price'] is None
    assert data['price_type'] == 'free'


# ---------- Фильтрация публикации и сортировка ----------


def test_index_excludes_unpublished_service(client, service):
    service.is_published = False
    service.save()
    assert index_props(client)['services'] == []
    assert Service.objects.count() == 1


def test_index_services_sorted_by_sort_order(client, db):
    Service.objects.create(name='Вторая', slug='second', sort_order=5)
    Service.objects.create(name='Первая', slug='first', sort_order=0)
    Service.objects.create(name='Третья', slug='third', sort_order=5)
    slugs = [s['slug'] for s in index_props(client)['services']]
    assert slugs == ['first', 'second', 'third']


def test_index_receives_seeded_services(db, client):
    """После seed_demo главная отдаёт ровно шесть опубликованных услуг."""
    call_command('seed_demo')
    services = index_props(client)['services']
    assert len(services) == 6
    assert Service.objects.published().count() == 6
    slugs = [s['slug'] for s in services]
    assert slugs == ['banya', 'chan', 'breakfast', 'rental', 'campfire-set', 'late-checkout']
    for service in services:
        assert service['name']
        assert service['description']
        assert service['price'] is not None
        assert service['price_type'] in {'fixed', 'per_person', 'per_hour', 'free'}


def test_index_excludes_unpublished_seed_service(db, client):
    call_command('seed_demo')
    Service.objects.filter(slug='chan').update(is_published=False)
    slugs = [s['slug'] for s in index_props(client)['services']]
    assert 'chan' not in slugs
    assert len(slugs) == 5


# ---------- Совместимость пропсов главной ----------


def test_index_keeps_name_cabins_and_scenarios_props(client, service):
    props = index_props(client)
    assert props['name'] == 'Tish'
    assert props['cabins'] == []
    assert props['scenarios'] == []
    assert [s['slug'] for s in props['services']] == ['banya']


# ---------- Сериализация (unit) ----------


def test_serialize_service_matches_contract(service):
    data = serialize_service(service)
    assert data.slug == 'banya'
    assert data.price == '3500.00'
    assert data.image_key == 'spa-cover'
