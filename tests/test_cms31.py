from dataclasses import asdict

import pytest
from django.core.management import call_command
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from tish.models import BookingRequest, FAQItem, GalleryImage, PageContent, Service, SiteSettings, StayScenario, TerritoryPoint
from tish.serializers import serialize_site_settings

INERTIA = {'HTTP_X_INERTIA': 'true'}
COLLECTIONS = [
    ('scenarios', 'scenarios', StayScenario),
    ('services', 'services', Service),
    ('territory', 'territory_points', TerritoryPoint),
    ('gallery', 'gallery_images', GalleryImage),
    ('faq', 'faq_items', FAQItem),
]


@pytest.fixture
def demo_site(db) -> SiteSettings:
    call_command('seed_demo', verbosity=0)
    return SiteSettings.objects.get(key=SiteSettings.KEY)


def test_site_settings_public_allowlist(settings) -> None:
    site = SiteSettings(
        name='Комплекс QA', slogan='Слоган', description='Описание', phone='+1 202-555-0100',
        email='public@example.com', address='Публичный адрес', telegram='https://t.me/example',
        whatsapp='https://wa.me/12025550100', meta_title='SEO', meta_description='SEO описание',
        logo='brand/logo.webp', favicon='brand/favicon.png', enable_services=False,
    )
    assert asdict(serialize_site_settings(site)) == {
        'name': site.name, 'slogan': site.slogan, 'description': site.description,
        'phone': site.phone, 'email': site.email, 'address': site.address,
        'telegram_url': site.telegram, 'whatsapp_url': site.whatsapp,
        'meta_title': site.meta_title, 'meta_description': site.meta_description,
        'logo_url': f'{settings.MEDIA_URL}brand/logo.webp',
        'favicon_url': f'{settings.MEDIA_URL}brand/favicon.png',
        'enable_about': True, 'enable_scenarios': True, 'enable_services': False,
        'enable_territory': True, 'enable_gallery': True, 'enable_faq': True,
    }


@pytest.mark.parametrize('value', ['@tish_demo', '+7 (900) 000-00-00', '//example.com', 'javascript:void(0)'])
def test_only_explicit_web_links_are_public(value: str) -> None:
    site = serialize_site_settings(SiteSettings(telegram=value, whatsapp=value))
    assert site.telegram_url == site.whatsapp_url == ''


@pytest.mark.parametrize(('url', 'status', 'keys'), [
    ('/', 200, {'hero', 'wheel', 'about', 'scenarios', 'services', 'territory',
                'gallery_heading', 'faq_heading', 'booking', 'footer'}),
    ('/cabins/', 200, {'catalog', 'footer'}),
    ('/cabins/a-frame/', 200, {'cabin_detail', 'footer'}),
    ('/cabins/unknown/', 404, {'not_found', 'footer'}),
])
def test_public_pages_send_relevant_blocks_in_one_query(
    client: Client, demo_site: SiteSettings, url: str, status: int, keys: set[str],
) -> None:
    with CaptureQueriesContext(connection) as queries:
        response = client.get(url, **INERTIA)
    assert response.status_code == status
    props = response.json()['props']
    assert props['site_settings'] == asdict(serialize_site_settings(demo_site))
    assert set(props['page_content']) == keys
    for model in (SiteSettings, PageContent):
        assert sum(model._meta.db_table in query['sql'] for query in queries) == 1


def test_blocks_exclude_drafts_unknown_keys_and_internal_fields(client: Client, db) -> None:
    PageContent.objects.filter(key__in=['hero', 'about', 'booking']).update(is_published=False)
    PageContent.objects.create(key='unknown', title='Не публиковать')
    PageContent.objects.filter(key='wheel').update(
        title='Заголовок CMS', cta_url='javascript:void(0)', secondary_cta_url='#booking',
        items=[None, {'title': 'Тезис', 'private_note': 'Не публиковать'}],
    )
    props = client.get('/', **INERTIA).json()['props']
    blocks = props['page_content']
    assert {'hero', 'about', 'booking', 'unknown'}.isdisjoint(blocks)
    assert set(blocks['wheel']) == {
        'eyebrow', 'title', 'title_continuation', 'subtitle', 'body', 'cta_label', 'cta_url',
        'secondary_cta_label', 'secondary_cta_url', 'items',
    }
    assert blocks['wheel']['title'] == 'Заголовок CMS'
    assert blocks['wheel']['cta_url'] == ''
    assert blocks['wheel']['secondary_cta_url'] == '#booking'
    assert blocks['wheel']['items'] == [{'title': 'Тезис', 'text': ''}]
    assert props['visible_sections']['about'] is True
    assert not SiteSettings.objects.exists()


@pytest.mark.parametrize(('section', 'collection', 'model'), [('about', None, None), *COLLECTIONS])
def test_each_flag_controls_its_own_section(client: Client, demo_site, section, collection, model) -> None:
    flag = f'enable_{section}'
    with CaptureQueriesContext(connection) as enabled_queries:
        enabled = client.get('/', **INERTIA).json()['props']
    assert all(enabled['visible_sections'].values())
    SiteSettings.objects.filter(pk=demo_site.pk).update(**{flag: False})
    with CaptureQueriesContext(connection) as queries:
        disabled = client.get('/', **INERTIA).json()['props']
    assert disabled['visible_sections'] == {**enabled['visible_sections'], section: False}
    assert disabled['site_settings'][flag] is False
    if collection:
        assert enabled[collection]
        assert disabled[collection] == []
        table = model._meta.db_table
        assert sum(table in query['sql'] for query in queries) < sum(
            table in query['sql'] for query in enabled_queries
        )


@pytest.mark.parametrize(('section', 'collection', 'model'), COLLECTIONS)
def test_empty_or_unpublished_collections_hide_sections(client: Client, demo_site, section, collection, model) -> None:
    model.objects.update(is_published=False)
    props = client.get('/', **INERTIA).json()['props']
    assert props['site_settings'][f'enable_{section}'] is True
    assert props['visible_sections'][section] is False
    assert props[collection] == []


def test_booking_and_public_contract_without_content(client: Client, demo_site: SiteSettings) -> None:
    PageContent.objects.all().delete()
    SiteSettings.objects.update(**{f'enable_{key}': False for key in ('about', *(row[0] for row in COLLECTIONS))})
    props = client.get('/?cabin=a-frame', **INERTIA).json()['props']
    assert set(props) == {
        'name', 'cabins', 'scenarios', 'services', 'territory_points', 'gallery_images', 'faq_items',
        'booking_action', 'booking_cabin', 'booking_received', 'csrf_token', 'errors',
        'site_settings', 'page_content', 'page_meta', 'visible_sections',
    }
    assert props['name'] == 'Tish'
    assert props['page_content'] == {}
    assert props['booking_cabin'] == 'a-frame'
    assert props['csrf_token']
    private_fields = {'name': 'Гость CMS QA', 'phone': '+1 202-555-0142', 'comment': 'Личный комментарий QA'}
    response = client.post(props['booking_action'], {
        **private_fields, 'cabin': 'a-frame', 'guests': '2', 'consent': '1',
    }, **INERTIA)
    assert response.status_code == 303
    assert BookingRequest.objects.filter(**private_fields).exists()
    result = client.get(response['Location'], **INERTIA).json()['props']
    assert result['booking_received'] is True
    assert result['errors'] == {}
    for page in (result, *(client.get(url, **INERTIA).json()['props'] for url in (
        '/cabins/', '/cabins/a-frame/', '/cabins/unknown/',
    ))):
        assert all(value not in str(page) for value in private_fields.values())
