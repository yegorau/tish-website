import pytest
from django.urls import reverse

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
    from django.core.management import call_command

    call_command('seed_demo')


ADMIN_URLS = [
    'admin:tish_cabin_changelist',
    'admin:tish_cabintype_changelist',
    'admin:tish_amenity_changelist',
    'admin:tish_cabinimage_changelist',
    'admin:tish_service_changelist',
    'admin:tish_stayscenario_changelist',
    'admin:tish_faqitem_changelist',
    'admin:tish_sitesettings_changelist',
    'admin:tish_territorypoint_changelist',
]


@pytest.mark.parametrize('url_name', ADMIN_URLS)
def test_admin_changelist_loads(admin_client, seeded, url_name):
    response = admin_client.get(reverse(url_name))
    assert response.status_code == 200


@pytest.mark.parametrize(
    'model',
    [Cabin, CabinType, Amenity, CabinImage, Service, StayScenario, FAQItem, SiteSettings, TerritoryPoint],
)
def test_admin_add_page_loads(admin_client, seeded, model):
    response = admin_client.get(reverse(f'admin:tish_{model._meta.model_name}_add'))
    if model is SiteSettings:
        # Синглтон: добавление запрещено, пока запись существует.
        assert response.status_code == 403
    else:
        assert response.status_code == 200


def test_admin_change_page_loads(admin_client, seeded):
    cabin = Cabin.objects.get(slug='a-frame')
    response = admin_client.get(
        reverse('admin:tish_cabin_change', args=[cabin.pk])
    )
    assert response.status_code == 200


def test_admin_requires_login(client, seeded):
    response = client.get(reverse('admin:tish_cabin_changelist'))
    assert response.status_code == 302


def test_admin_search_and_filters(admin_client, seeded):
    response = admin_client.get(
        reverse('admin:tish_cabin_changelist'), {'q': 'барнхаус'}
    )
    assert response.status_code == 200
    response = admin_client.get(
        reverse('admin:tish_cabin_changelist'), {'is_published__exact': '1'}
    )
    assert response.status_code == 200


def test_admin_territory_search_and_filters(admin_client, seeded):
    response = admin_client.get(
        reverse('admin:tish_territorypoint_changelist'), {'q': 'баня'}
    )
    assert response.status_code == 200
    response = admin_client.get(
        reverse('admin:tish_territorypoint_changelist'), {'point_type__exact': 'cabin'}
    )
    assert response.status_code == 200
    response = admin_client.get(
        reverse('admin:tish_territorypoint_changelist'), {'is_published__exact': '1'}
    )
    assert response.status_code == 200
