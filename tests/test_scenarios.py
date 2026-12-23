"""Тесты передачи сценариев отдыха на главную страницу (этап 5.2)."""

import pytest
from django.core.management import call_command

from tish.models import Cabin, CabinType, Service, StayScenario
from tish.serializers import serialize_scenario_list


@pytest.fixture
def cabin_type(db):
    return CabinType.objects.create(name='А-фрейм', slug='a-frame')


@pytest.fixture
def cabin(db, cabin_type):
    return Cabin.objects.create(
        cabin_type=cabin_type, name='А-фрейм', slug='a-frame', max_guests=2
    )


@pytest.fixture
def second_cabin(db):
    cabin_type = CabinType.objects.create(name='Барнхаус', slug='barnhouse')
    return Cabin.objects.create(
        cabin_type=cabin_type, name='Барнхаус', slug='barnhouse', max_guests=4
    )


@pytest.fixture
def service(db):
    return Service.objects.create(name='Баня', slug='banya', price='3500.00')


@pytest.fixture
def scenario(db, cabin, service):
    scenario = StayScenario.objects.create(
        name='Вдвоём у озера',
        slug='for-two',
        short_description='Тихий уикенд для двоих.',
        description='Маршрут на два дня.',
        image_key='scenario-for-two',
        image_path='media/assets/scenarios/for-two.webp',
    )
    scenario.cabins.add(cabin)
    scenario.services.add(service)
    return scenario


def inertia_get(client, url):
    """GET с заголовком X-Inertia: ответ — чистый JSON страницы."""
    response = client.get(url, HTTP_X_INERTIA='true')
    assert response.headers['Content-Type'] == 'application/json'
    return response


def index_props(client):
    return inertia_get(client, '/').json()['props']


# ---------- Структура пропса scenarios ----------


def test_index_scenarios_component_level(client, db):
    page = inertia_get(client, '/').json()
    assert page['component'] == 'Index'
    assert page['props']['scenarios'] == []


def test_index_scenario_fields(client, scenario):
    scenarios = index_props(client)['scenarios']
    assert len(scenarios) == 1
    data = scenarios[0]
    assert data['id'] == scenario.pk
    assert data['slug'] == 'for-two'
    assert data['name'] == 'Вдвоём у озера'
    assert data['short_description'] == 'Тихий уикенд для двоих.'
    assert data['description'] == 'Маршрут на два дня.'
    assert data['image_key'] == 'scenario-for-two'
    assert data['image_path'] == 'media/assets/scenarios/for-two.webp'


def test_index_scenario_related_cabins(client, scenario, cabin):
    data = index_props(client)['scenarios'][0]
    assert [c['slug'] for c in data['cabins']] == ['a-frame']
    card = data['cabins'][0]
    assert card['name'] == 'А-фрейм'
    assert card['url'] == '/cabins/a-frame/'
    assert card['max_guests'] == 2
    assert card['price_is_demo'] is True


def test_index_scenario_related_services(client, scenario):
    data = index_props(client)['scenarios'][0]
    assert data['services'] == [
        {
            'slug': 'banya',
            'name': 'Баня',
            'description': '',
            'price': '3500.00',
            'price_type': 'fixed',
            'image_key': '',
            'image_path': '',
            'image_alt': '',
        }
    ]


# ---------- Фильтрация публикации ----------


def test_index_excludes_unpublished_scenario(client, scenario):
    scenario.is_published = False
    scenario.save()
    assert index_props(client)['scenarios'] == []
    assert StayScenario.objects.count() == 1


def test_index_scenario_excludes_unpublished_cabin(
    client, scenario, cabin, second_cabin
):
    scenario.cabins.add(second_cabin)
    second_cabin.is_published = False
    second_cabin.save()
    data = index_props(client)['scenarios'][0]
    assert [c['slug'] for c in data['cabins']] == ['a-frame']


def test_index_scenario_excludes_unpublished_service(client, scenario, service):
    hidden = Service.objects.create(
        name='Скрытая услуга', slug='hidden-service', is_published=False
    )
    scenario.services.add(hidden)
    data = index_props(client)['scenarios'][0]
    assert [s['slug'] for s in data['services']] == ['banya']


# ---------- Сортировка и демоданные ----------


def test_index_scenarios_sorted_by_sort_order(client, cabin, service):
    second = StayScenario.objects.create(
        name='Первый', slug='first', sort_order=0
    )
    second.cabins.add(cabin)
    second.services.add(service)
    StayScenario.objects.create(name='Второй', slug='second', sort_order=5)
    slugs = [s['slug'] for s in index_props(client)['scenarios']]
    assert slugs == ['first', 'second']


def test_index_receives_seeded_scenarios(db, client):
    """После seed_demo главная отдаёт ровно четыре опубликованных сценария."""
    call_command('seed_demo')
    scenarios = index_props(client)['scenarios']
    assert len(scenarios) == 4
    assert StayScenario.objects.published().count() == 4
    slugs = [s['slug'] for s in scenarios]
    assert slugs == ['for-two', 'family-weekend', 'company', 'quiet-day']
    assert [s['image_path'] for s in scenarios] == [
        '/static/images/cabins/cabin-lake-house-cover.png',
        '/static/images/cabins/cabin-family-lodge-cover.png',
        '/static/images/atmosphere/atmosphere-campfire.png',
        '/static/images/hero/hero-scene-02-forest.webp',
    ]
    for scenario in scenarios:
        assert scenario['id'] > 0
        assert scenario['name']
        assert scenario['short_description']
        assert scenario['image_key']
        assert scenario['image_alt']
        assert scenario['cabins'], f"{scenario['slug']}: нет связанных домиков"
        assert scenario['services'], f"{scenario['slug']}: нет связанных услуг"
        for cabin in scenario['cabins']:
            assert cabin['url'] == f"/cabins/{cabin['slug']}/"
            assert Cabin.objects.filter(
                slug=cabin['slug'], is_published=True
            ).exists()


def test_index_scenario_excludes_unpublished_seed_cabin(db, client):
    """Неопубликованный демодомик исчезает из связей сценария, но не ломает ответ."""
    call_command('seed_demo')
    cabin = Cabin.objects.get(slug='a-frame')
    cabin.is_published = False
    cabin.save()
    scenarios = index_props(client)['scenarios']
    assert len(scenarios) == 4
    for scenario in scenarios:
        assert all(
            cabin['slug'] != 'a-frame' for cabin in scenario['cabins']
        )


# ---------- Совместимость пропсов главной ----------


def test_index_keeps_name_and_cabins_props(client, scenario, cabin):
    props = index_props(client)
    assert props['name'] == 'Tish'
    assert [c['slug'] for c in props['cabins']] == ['a-frame']


# ---------- Сериализация (unit) ----------


def test_serialize_scenario_list_matches_contract(
    scenario, cabin, service, second_cabin
):
    scenario.cabins.add(second_cabin)
    data = serialize_scenario_list(scenario)
    assert data.id == scenario.pk
    assert data.slug == 'for-two'
    assert [c.slug for c in data.cabins] == ['a-frame', 'barnhouse']
    assert [s.slug for s in data.services] == ['banya']
