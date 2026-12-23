import pytest
from django.core.management import call_command
from django.test import Client
from django.utils.html import escape

from tish.models import Cabin, SiteSettings


@pytest.mark.parametrize(('path', 'status'), [
    ('/', 200), ('/cabins/', 200), ('/cabins/a-frame/', 200), ('/cabins/not-a-cabin/', 404),
])
def test_resolved_metadata_matches_direct_html_and_inertia(
    client: Client, db, path: str, status: int,
) -> None:
    call_command('seed_demo', verbosity=0)
    site_title = 'Бренд <новый> & лес'
    site_description = 'Описание «сайта» & "QA"'
    SiteSettings.objects.update(meta_title=site_title, meta_description=site_description, favicon='brand/icon.png')
    Cabin.objects.filter(slug='a-frame').update(meta_title='SEO домика', meta_description='')
    title = 'SEO домика' if path == '/cabins/a-frame/' else site_title
    html = client.get(path)
    inertia = client.get(path, HTTP_X_INERTIA='true')
    assert html.status_code == inertia.status_code == status
    assert inertia.json()['props']['page_meta'] == {'title': title, 'description': site_description}
    assert f'<title>{escape(title)}</title>' in html.content.decode()
    assert f'content="{escape(site_description)}"' in html.content.decode()
    assert 'rel="icon" href="/media/brand/icon.png"' in html.content.decode()


@pytest.mark.parametrize(('path', 'title'), [
    ('/', 'Лес — Архитектура тишины'), ('/cabins/', 'Домики — Лес'),
    ('/cabins/a-frame/', 'А-фрейм — Лес'), ('/cabins/not-a-cabin/', 'Страница не найдена — Лес'),
])
def test_empty_seo_uses_brand_and_fallback_description(client: Client, db, path: str, title: str) -> None:
    call_command('seed_demo', verbosity=0)
    SiteSettings.objects.update(name='Лес', meta_title=' ', meta_description='', description='')
    Cabin.objects.update(meta_title='', meta_description='')
    props = client.get(path, HTTP_X_INERTIA='true').json()['props']
    assert props['page_meta']['title'] == title
    assert props['page_meta']['description']
