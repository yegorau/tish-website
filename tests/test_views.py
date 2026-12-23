import pytest
from django.core.management import call_command
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from tish.models import Cabin


def test_index_page_renders(client, db):
    response = client.get('/')
    assert response.status_code == 200


def test_unknown_url_uses_public_404(client: Client, settings, db) -> None:
    settings.DEBUG = False
    response = client.get('/missing-page/', HTTP_X_INERTIA='true')
    assert response.status_code == 404
    assert response.json()['component'] == 'Errors/NotFound'
    assert response.json()['props']['slug'] == ''


@pytest.mark.django_db
@pytest.mark.parametrize(('path', 'query_budget'), [('/', 14), ('/cabins/', 5), ('/cabins/a-frame/', 7)])
def test_public_pages_query_budget(client: Client, path: str, query_budget: int) -> None:
    call_command('seed_demo', verbosity=0)
    with CaptureQueriesContext(connection) as queries:
        response = client.get(path, HTTP_X_INERTIA='true')
    assert response.status_code == 200
    assert len(queries) <= query_budget


@pytest.mark.django_db
def test_unpublished_cabin_type_hides_related_cabin(client: Client) -> None:
    call_command('seed_demo', verbosity=0)
    cabin = Cabin.objects.select_related('cabin_type').get(slug='a-frame')
    cabin.cabin_type.is_published = False
    cabin.cabin_type.save(update_fields=['is_published'])
    slug = cabin.slug
    headers = {'HTTP_X_INERTIA': 'true'}
    index = client.get('/', {'cabin': slug}, **headers).json()['props']
    catalog = client.get('/cabins/', **headers).json()['props']
    assert index['booking_cabin'] == ''
    assert all(item['slug'] != slug for props in (index, catalog) for item in props['cabins'])
    assert all(item['slug'] != slug for scenario in index['scenarios'] for item in scenario['cabins'])
    point = next(point for point in index['territory_points'] if point['slug'] == slug)
    assert point['cabin'] is None
    assert client.get(f'/cabins/{slug}/', **headers).status_code == 404
    payload = {'name': 'Гость QA', 'phone': '+1 202-555-0100', 'cabin': slug, 'guests': 2, 'consent': '1'}
    client.post('/booking/request/', payload, **headers)
    assert set(client.get('/', **headers).json()['props']['errors']) == {'cabin'}


def test_healthcheck(client):
    response = client.get('/healthcheck/')
    assert response.status_code == 200
