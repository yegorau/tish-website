from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import os
import re
from pathlib import Path
from types import ModuleType
from urllib.parse import urlsplit

import pytest
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.urls import path
from django.views.static import serve
from PIL import Image
from playwright.sync_api import Browser, Page, Response, expect, sync_playwright

from tish import urls
from tish.models import (
    BookingRequest, Cabin, CabinImage, FAQItem, GalleryImage, PageContent, Service, SiteSettings,
    StayScenario, TerritoryPoint,
)

PLACEHOLDER_PATHS = {
    f'/{path}' for path in re.findall(
        r'\| placeholder \| `(media/[^`]+)`',
        (Path(__file__).resolve().parents[1] / 'ASSET_MANIFEST.md').read_text(encoding='utf-8'),
    )
}


@pytest.fixture
def browser(site: str) -> Iterator[Browser]:
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE'))
        try:
            yield instance
        finally:
            instance.close()


@pytest.fixture
def site(transactional_db, live_server, django_user_model) -> str:
    call_command('seed_demo', verbosity=0)
    django_user_model.objects.create_superuser(username='qa-admin', password='local-qa-only')
    return live_server.url


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    page = browser.new_page(viewport={'width': 390, 'height': 844}, reduced_motion='reduce', has_touch=True)
    problems = []
    page.on('pageerror', lambda error: problems.append(str(error)))
    page.set_default_timeout(5000)
    page.on('console', lambda message: problems.append(message.text)
            if message.type in ('error', 'warning') and not message.text.startswith('Failed to load resource:')
            else None)
    page.on('requestfailed', lambda request: problems.append(f'{request.failure}: {request.url}')
            if request.failure != 'net::ERR_ABORTED' else None)

    def check_resource(response: Response) -> None:
        if response.status < 400 or response.request.resource_type == 'document':
            return
        if (
            response.status == 404 and response.request.resource_type == 'image'
            and urlsplit(response.url).path in PLACEHOLDER_PATHS
        ):
            return
        problems.append(f'{response.status}: {response.url}')

    page.on('response', check_resource)
    yield page
    page.close()
    assert not problems, problems


@pytest.mark.parametrize('width', [390, 768, 1440])
def test_cms_section_visibility(page: Page, site: str, width: int) -> None:
    page.set_viewport_size({'width': width, 'height': 900})
    section_ids = ['about', 'scenarios', 'services', 'territory', 'gallery', 'faq']

    def assert_sections(expected: list[str]) -> None:
        expect(page.locator('#hero-title')).to_be_visible()
        expect(page.locator('#booking form')).to_be_visible()
        ids = page.locator('main > [id]').evaluate_all('(elements) => elements.map(element => element.id)')
        assert ids == ['cabins', *expected, 'booking']
        assert page.locator('a[href^="#"]').evaluate_all(
            '(links) => links.every(link => document.getElementById(link.hash.slice(1)))'
        )
        assert page.evaluate('document.documentElement.scrollWidth === document.documentElement.clientWidth')

    page.goto(site)
    assert_sections(section_ids)
    expect(page.locator('a[href="#territory"]')).to_have_count(2)
    page.get_by_role('link', name='Смотреть территорию').click()
    expect(page).to_have_url(f'{site}/#territory')
    expect(page.locator('#territory')).to_be_in_viewport()
    page.get_by_role('link', name='К началу', exact=True).click()
    expect(page).to_have_url(f'{site}/#top')

    site_settings = SiteSettings.objects.filter(key=SiteSettings.KEY)
    with ThreadPoolExecutor(max_workers=1) as worker:
        worker.submit(site_settings.update, **{f'enable_{key}': False for key in section_ids}).result()
        worker.submit(PageContent.objects.update, is_published=False).result()
    page.goto(site)
    assert_sections([])
    expect(page.locator('a[href="#territory"]')).to_have_count(0)
    page.get_by_role('link', name='Выбрать домик').click()
    expect(page).to_have_url(f'{site}/#cabins')
    expect(page.locator('#cabins')).to_be_in_viewport()
    page.get_by_role('link', name='К началу', exact=True).click()
    expect(page).to_have_url(f'{site}/#top')
    menu = page.get_by_role('button', name='Меню')
    if menu.is_visible():
        menu.click()
    page.get_by_role('navigation', name='Основная навигация').get_by_role('link', name='Домики').click()
    expect(page).to_have_url(f'{site}/cabins/')
    page.locator('#catalog h3 a').filter(has_text='Барнхаус').click()
    expect(page).to_have_url(f'{site}/cabins/barnhouse/')
    page.locator('#inquiry').get_by_role('link', name='Оставить заявку').click()
    expect(page).to_have_url(f'{site}/?cabin=barnhouse#booking')
    expect(page.locator('#booking select').first).to_have_value('barnhouse')

    with ThreadPoolExecutor(max_workers=1) as worker:
        worker.submit(site_settings.update, **{f'enable_{key}': True for key in section_ids}).result()
        worker.submit(TerritoryPoint.objects.update, is_published=False).result()
    page.goto(site)
    assert_sections([key for key in section_ids if key != 'territory'])
    expect(page.locator('a[href="#territory"]')).to_have_count(0)


@pytest.fixture
def cms_media(settings, tmp_path) -> None:
    # The live server has no Granian /media mount. Expose only the test uploads.
    settings.MEDIA_ROOT = tmp_path
    urlconf = ModuleType('cms_media_urls')
    urlconf.urlpatterns = [path('media/<path:path>', serve, {'document_root': tmp_path}), *urls.urlpatterns]
    urlconf.handler404 = urls.handler404
    settings.ROOT_URLCONF = urlconf


@pytest.mark.parametrize('width', [390, 768, 1440])
def test_cms_editorial_content_and_brand(cms_media, page: Page, site: str, width: int) -> None:
    page.set_viewport_size({'width': width, 'height': 900})
    seo = 'Лес & Озеро <QA>'
    logo_data = BytesIO()
    icon_data = BytesIO()
    Image.new('RGB', (120, 32), 'green').save(logo_data, 'PNG')
    Image.new('RGB', (32, 32), 'blue').save(icon_data, 'PNG')

    def edit_cms() -> tuple[str, str]:
        settings = SiteSettings.objects.get(key=SiteSettings.KEY)
        settings.name = 'Лес и озеро'
        settings.meta_title = seo
        settings.meta_description = 'Описание сайта & «QA»'
        settings.phone = '+1 (202) 555-0100'
        settings.email = 'qa@example.com'
        settings.address = 'Адрес QA'
        settings.telegram = 'https://t.me/example'
        settings.whatsapp = 'https://wa.me/12025550100'
        settings.logo.save('logo.png', ContentFile(logo_data.getvalue()), save=False)
        settings.favicon.save('favicon.png', ContentFile(icon_data.getvalue()), save=False)
        settings.save()
        blocks = {
            'hero': {'title': 'Герой <QA>', 'cta_label': 'К домикам', 'secondary_cta_label': '', 'secondary_cta_url': '',
                     'items': [{'title': 'Сцена леса', 'text': ''}, {'title': 'Сцена озера', 'text': 'Вторая строка'}]},
            'wheel': {'title': 'Выбор QA', 'eyebrow': 'Домики QA', 'cta_label': 'Узнать больше'},
            'about': {'title': 'О пространстве QA', 'body': 'Вводный текст QA',
                      'items': [{'title': 'Преимущество QA', 'text': 'Описание преимущества'}]},
            'scenarios': {'title': 'Сценарии QA', 'subtitle': 'Вводный текст сценариев QA'},
            'services': {'title': 'Услуги QA'}, 'territory': {'title': 'Территория QA'},
            'gallery_heading': {'title': 'Галерея QA'}, 'faq_heading': {'title': 'Вопросы QA'},
            'booking': {'title': 'Заявка QA', 'cta_label': 'Отправить запрос'},
            'footer': {'subtitle': 'Футер QA', 'eyebrow': 'Пометка QA'},
            'catalog': {'title': 'Каталог QA', 'items': [{'title': 'Сколько гостей?', 'text': ''}]},
            'cabin_detail': {'title': 'Внутри QA', 'cta_label': 'Связаться с нами'},
            'not_found': {'title': 'Ошибка QA', 'cta_url': 'javascript:void(0)'},
        }
        for key, changes in blocks.items():
            PageContent.objects.filter(key=key).update(**changes)
        Cabin.objects.filter(slug='a-frame').update(meta_title='SEO А-фрейма', meta_description='Описание А-фрейма')
        return settings.logo.url, settings.favicon.url

    with ThreadPoolExecutor(max_workers=1) as worker:
        logo_url, favicon_url = worker.submit(edit_cms).result()
    response = page.goto(site)
    assert response and f'rel="icon" href="{favicon_url}"' in response.text()
    expect(page).to_have_title(seo)
    expect(page.locator('meta[name="description"]')).to_have_attribute('content', 'Описание сайта & «QA»')
    logo = page.get_by_role('link', name='Лес и озеро — главная')
    expect(logo.locator('img')).to_have_attribute('src', logo_url)
    expect(logo.locator('img')).to_have_js_property('naturalWidth', 120)
    expect(logo.locator('img')).to_have_css('object-fit', 'contain')
    assert page.request.get(f'{site}{favicon_url}').ok
    expect(page.locator('link[rel="icon"]')).to_have_attribute('href', favicon_url)
    for selector, text in {
        '#hero-title': 'Герой <QA>', '#about-title': 'О пространстве QA', '#scenarios-title': 'Сценарии QA',
        '#services-title': 'Услуги QA', '#territory-title': 'Территория QA', '#gallery-title': 'Галерея QA',
        '#faq-title': 'Вопросы QA', '#booking-title': 'Заявка QA', '#cabin-choice-title': 'Домики QA',
    }.items():
        expect(page.locator(selector)).to_contain_text(text)
    expect(page.locator('#about')).to_contain_text('Вводный текст QA')
    expect(page.locator('#about')).to_contain_text('Преимущество QA — Описание преимущества')
    expect(page.locator('#scenarios')).to_contain_text('Вводный текст сценариев QA')
    expect(page.get_by_role('button', name='Отправить запрос')).to_be_visible()
    expect(page.locator('#booking form')).to_contain_text('Заявка не подтверждает бронирование.')
    footer = page.locator('footer')
    for value in ('Лес и озеро', 'Адрес QA', 'Футер QA', 'Пометка QA'):
        expect(footer).to_contain_text(value)
    expect(footer.get_by_role('link', name='+1 (202) 555-0100')).to_have_attribute('href', 'tel:+12025550100')
    expect(footer.get_by_role('link', name='qa@example.com')).to_have_attribute('href', 'mailto:qa@example.com')
    for label, href in [('Telegram', 'https://t.me/example'), ('WhatsApp', 'https://wa.me/12025550100')]:
        expect(footer.get_by_role('link', name=label)).to_have_attribute('href', href)
        expect(footer.get_by_role('link', name=label)).to_have_attribute('rel', 'noopener noreferrer')
    expect(page.locator('.hero__text-link')).to_have_count(0)
    page.emulate_media(reduced_motion='no-preference')
    expect(page.locator('.hero__line--forest')).to_have_text('Сцена леса')
    expect(page.locator('.hero__line--lake')).to_contain_text('Вторая строка')
    page.emulate_media(reduced_motion='reduce')
    page.get_by_role('link', name='К домикам').click()
    expect(page).to_have_url(f'{site}/#cabins')
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')

    # Use an actual Inertia visit to verify head elements are replaced, not duplicated.
    with ThreadPoolExecutor(max_workers=1) as worker:
        worker.submit(SiteSettings.objects.update, favicon='', phone='', email='', telegram='', whatsapp='').result()
    page.evaluate('window.cmsNavigationMarker = true')
    menu = page.get_by_role('button', name='Меню')
    if menu.is_visible():
        menu.click()
    page.get_by_role('navigation', name='Основная навигация').get_by_role('link', name='Домики').click()
    expect(page).to_have_url(f'{site}/cabins/')
    assert page.evaluate('window.cmsNavigationMarker')
    expect(page.locator('h1')).to_contain_text('Каталог QA')
    expect(page.get_by_label('Сколько гостей?')).to_be_visible()
    expect(page.locator('link[rel="icon"]')).to_have_attribute('href', 'data:,')
    expect(page.locator('head title, head meta[name="description"]')).to_have_count(2)
    expect(page.locator('footer .site-footer__contacts')).to_have_count(0)
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
    page.locator('#catalog h3 a').filter(has_text='А-фрейм').click()
    expect(page).to_have_title('SEO А-фрейма')
    expect(page.locator('meta[name="description"]')).to_have_attribute('content', 'Описание А-фрейма')
    expect(page.locator('.show-content h2')).to_contain_text('Внутри QA')
    expect(page.locator('#inquiry a')).to_have_attribute('href', '/?cabin=a-frame#booking')
    expect(page.locator('#inquiry a')).to_contain_text('Связаться с нами')
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')

    response = page.goto(f'{site}/cabins/missing/')
    assert response and response.status == 404
    expect(page).to_have_title(seo)
    expect(page.locator('h1')).to_contain_text('Ошибка QA')
    expect(page.get_by_role('link', name='Вернуться в каталог')).to_have_attribute('href', '/cabins/')
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')

    with ThreadPoolExecutor(max_workers=1) as worker:
        worker.submit(PageContent.objects.filter(key='hero').update, is_published=False).result()
        worker.submit(PageContent.objects.filter(key='about').update, title='', body=' ', items=[]).result()
        worker.submit(SiteSettings.objects.update, logo='').result()
    page.goto(site)
    expect(page.locator('#hero-title')).to_have_text('Лес и озеро')
    expect(page.locator('#about-title')).to_contain_text('Ближе к природе.')
    expect(page.get_by_role('link', name='Лес и озеро — главная')).to_have_text('Лес и озеро')
    expect(page.locator('.hero__text-link')).to_have_attribute('href', '#territory')


def test_canonical_catalog_and_history(page: Page, site: str) -> None:
    response = page.goto(f'{site}/cabins')
    assert response and response.status == 200 and response.request.redirected_from
    expect(page).to_have_url(f'{site}/cabins/')
    catalog = page.get_by_role('heading', name=re.compile('Найдите свой'))
    expect(catalog).to_be_visible()
    expect(page.locator('#about, #booking, #hero-title')).to_have_count(0)
    back_to_top = page.get_by_role('link', name='К началу', exact=True)
    expect(back_to_top).to_have_attribute('href', '#top')
    back_to_top.tap()
    expect(page).to_have_url(f'{site}/cabins/#top')
    page.reload()
    expect(catalog).to_be_visible()
    page.locator('#catalog h3 a').filter(has_text='Барнхаус').tap()
    expect(page).to_have_url(f'{site}/cabins/barnhouse/')
    expect(page.get_by_role('heading', name='Барнхаус', exact=True)).to_be_visible()
    page.reload()
    expect(page.get_by_role('heading', name='Барнхаус', exact=True)).to_be_visible()
    page.go_back()
    expect(catalog).to_be_visible()
    expect(page.locator('#about, #booking, #hero-title')).to_have_count(0)
    page.go_forward()
    expect(page.get_by_role('heading', name='Барнхаус', exact=True)).to_be_visible()
    page.get_by_role('link', name='ТИШЬ — главная').tap()
    expect(page.locator('#hero-title')).to_be_visible()
    page.get_by_role('button', name='Меню').tap()
    page.get_by_role('link', name='Домики', exact=True).tap()
    expect(page).to_have_url(f'{site}/cabins/')
    expect(catalog).to_be_visible()
    page.go_back()
    expect(page.locator('#hero-title')).to_be_visible()
    expect(page.locator('#catalog')).to_have_count(0)
    page.go_forward()
    expect(catalog).to_be_visible()
    expect(page.locator('#about, #booking, #hero-title')).to_have_count(0)
    for url_path, title in (
        ('/cabins/missing-demo-cabin/', 'Страница не найдена.'),
        ('/missing-demo-page/', 'Страница не найдена.'),
    ):
        response = page.goto(f'{site}{url_path}')
        assert response and response.status == 404
        expect(page.get_by_role('heading', name=title)).to_be_visible()
        expect(page.get_by_role('link', name='Вернуться в каталог')).to_have_attribute('href', '/cabins/')
    response = page.goto(f'{site}/admin/')
    assert response and urlsplit(page.url).path == '/admin/login/'


def test_booking_from_selected_cabin(page: Page, site: str) -> None:
    page.goto(site)
    page.get_by_role('link', name='Выбрать домик').tap()
    expect(page).to_have_url(f'{site}/#cabins')
    options = page.get_by_role('list', name='Выбор домика')
    barnhouse = options.get_by_role('button', name='Барнхаус')
    barnhouse.tap()
    expect(barnhouse).to_have_attribute('aria-pressed', 'true')
    page.locator('#cabins').get_by_role('link', name='Подробнее').tap()
    expect(page).to_have_url(f'{site}/cabins/barnhouse/')
    page.locator('#inquiry').get_by_role('link', name='Оставить заявку').tap()
    expect(page).to_have_url(f'{site}/?cabin=barnhouse#booking', timeout=3000)
    form = page.get_by_role('form', name='Заявка на проживание')
    expect(page.locator('#booking')).to_be_in_viewport()
    expect(form.get_by_label('Домик', exact=True)).to_have_value('barnhouse')
    page.reload()
    expect(page.locator('#booking')).to_be_in_viewport()
    expect(form.get_by_label('Домик', exact=True)).to_have_value('barnhouse')
    form.get_by_label('Имя').fill('Синтетическая заявка QA')
    form.get_by_label('Телефон').fill('+1 202-555-0100')
    guests = form.get_by_label('Количество гостей')
    guests.fill('5')
    form.get_by_label('Дата заезда').fill('2099-01-01')
    form.get_by_label('Дата выезда').fill('2099-01-02')
    form.get_by_role('checkbox').check()
    submit = form.get_by_role('button', name='Оставить заявку')
    submit.tap()
    expect(form.get_by_text('В выбранном домике можно разместить до 4 гостей.')).to_be_visible()
    expect(guests).to_be_focused()
    expect(form.get_by_label('Домик', exact=True)).to_have_value('barnhouse')
    guests.fill('2')
    with page.expect_response(lambda response: response.url.endswith('/booking/request/')
                              and response.request.method == 'POST') as submission:
        submit.tap()
    assert submission.value.status == 303
    expect(form.get_by_role('status')).to_contain_text('Заявка получена')
    with ThreadPoolExecutor(max_workers=1) as worker:
        booking = worker.submit(BookingRequest.objects.select_related('cabin').get).result()
    assert booking.cabin.slug == 'barnhouse'
    assert booking.status == BookingRequest.Status.NEW
    assert booking.name == 'Синтетическая заявка QA'
    assert booking.guests == 2
    assert booking.check_in.isoformat() == '2099-01-01'
    page.reload()
    expect(form.get_by_label('Имя')).to_be_empty()
    with ThreadPoolExecutor(max_workers=1) as worker:
        assert worker.submit(BookingRequest.objects.count).result() == 1


@pytest.mark.parametrize('width', [320, 390, 768, 1024, 1440])
def test_responsive_pages(page: Page, site: str, width: int) -> None:
    page.set_viewport_size({'width': width, 'height': 900})
    with ThreadPoolExecutor(max_workers=1) as worker:
        slugs = worker.submit(list, Cabin.objects.values_list('slug', flat=True)).result()
    paths = ['/', '/cabins/', *(f'/cabins/{slug}/' for slug in slugs)]
    for url_path in paths:
        response = page.goto(f'{site}{url_path}')
        assert response and response.status == 200
        expect(page.locator('h1')).to_be_visible()
        page.evaluate('document.fonts.ready.then(() => true)')
        overflow = page.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
        assert overflow <= 0, f'{width}px {url_path}: {overflow}px overflow'
        title_fits = page.locator('h1').evaluate('''(heading) => {
            const range = document.createRange();
            range.selectNodeContents(heading);
            return [...range.getClientRects()].every((rect) => rect.left >= 0 && rect.right <= innerWidth + 1);
        }''')
        assert title_fits, f'{width}px {path}: h1 text exceeds viewport'
        controls = page.locator(
            '#booking input:not([type=checkbox]), #booking select, .catalog-filters select, .cta-button',
        )
        for control in controls.all():
            rect = control.bounding_box()
            assert rect and rect['height'] >= 44, f'{width}px {path}: undersized control {rect}'
            assert rect['x'] >= 0 and rect['x'] + rect['width'] <= width + 1, f'{width}px {path}: clipped control {rect}'


@pytest.mark.parametrize('width', [320, 390, 768, 1024, 1440])
def test_public_controls(page: Page, site: str, width: int) -> None:
    page.set_viewport_size({'width': width, 'height': 900})
    response = page.goto(site)
    assert response and response.status == 200
    menu = page.get_by_role('button', name='Меню')
    if menu.is_visible():
        menu.tap()
        page.get_by_role('navigation', name='Основная навигация').get_by_role('link', name='Домики').focus()
        page.keyboard.press('Escape')
        expect(menu).to_be_focused()
        menu.tap()
    page.get_by_role('navigation', name='Основная навигация').get_by_role('link', name='Домики').tap()
    expect(page).to_have_url(f'{site}/cabins/')
    page.get_by_label('Гости', exact=True).select_option('6')
    expect(page.locator('#catalog article')).to_have_count(1)
    page.get_by_label('Тип размещения').select_option(index=1)
    expect(page.get_by_text('Ничего не найдено')).to_be_visible()
    page.get_by_role('link', name='ТИШЬ — главная').tap()
    expect(page).to_have_url(f'{site}/')
    page.get_by_role('link', name='Выбрать домик').tap()
    if width < 768:
        options = page.get_by_role('list', name='Выбор домика')
        barnhouse = options.get_by_role('button', name='Барнхаус')
        barnhouse.tap()
    else:
        wheel = page.get_by_role('region', name='Выбор домика')
        wheel.press('ArrowDown')
        barnhouse = wheel.get_by_role('button', name='Барнхаус')
    expect(barnhouse).to_have_attribute('aria-pressed', 'true')
    expect(page.locator('#cabins h3')).to_have_text('Барнхаус')
    photo = page.locator('#cabins').get_by_role('img', name='Экстерьер домика «Барнхаус»')
    expect(photo).to_have_attribute('src', '/static/images/cabins/cabin-barnhouse-cover.png')
    assert photo.evaluate('img => img.complete && img.naturalWidth > 0')

    for section in ('scenarios', 'services'):
        options = page.locator(f'#{section}').get_by_role('button')
        options.first.press('ArrowDown')
        expect(options.nth(1)).to_be_focused()
        expect(options.nth(1)).to_have_attribute('aria-pressed', 'true')
    expect(page.locator('#scenarios-detail').get_by_role('link').first).to_have_attribute('href', re.compile(r'^/cabins/'))

    page.evaluate("scrollTo({top: 0, behavior: 'instant'})")
    page.get_by_role('link', name='Смотреть территорию').tap()
    expect(page.locator('#territory')).to_be_in_viewport()
    marker = page.get_by_role('button', name='На схеме: Барнхаус')
    marker.tap()
    expect(page.locator('#territory-detail').get_by_role('link')).to_have_attribute('href', '/cabins/barnhouse/')
    page.locator('.territory__list').get_by_role('button', name=re.compile('А-фрейм')).press('Space')
    expect(page.locator('#territory-detail').get_by_role('link')).to_have_attribute('href', '/cabins/a-frame/')

    opener = page.get_by_role('button', name=re.compile('Открыть кадр:')).first
    opener.tap()
    dialog = page.get_by_role('dialog', name='Просмотр галереи')
    expect(dialog).to_be_visible()
    expect(dialog.get_by_role('button', name='Закрыть галерею')).to_be_focused()
    dialog.get_by_role('button', name='Следующий кадр').tap()
    page.keyboard.press('ArrowLeft')
    page.keyboard.press('Escape')
    expect(dialog).not_to_be_visible()
    expect(opener).to_be_focused()

    question = page.locator('#faq').get_by_role('button').first
    question.press('Enter')
    expect(question).to_have_attribute('aria-expanded', 'true')
    question.press('Space')
    expect(question).to_have_attribute('aria-expanded', 'false')
    page.get_by_role('link', name='К началу', exact=True).tap()
    expect(page.locator('#top')).to_be_in_viewport()
    assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
    expect(page.locator('.hero__stage')).to_have_css('position', 'relative')
    expect(page.locator('.hero img')).to_have_count(1)
    expect(page.locator('.hero img')).to_have_css('transform', 'none')
    assert not page.locator('a[href="#"]').count()


@pytest.mark.parametrize('width', [390, 768, 1440])
def test_site_media(page: Page, site: str, width: int) -> None:
    page.set_viewport_size({'width': width, 'height': 900})
    page.goto(site)
    response = page.request.get(site, headers={'X-Inertia': 'true'})
    assert response.ok
    props = response.json()['props']

    def check_photo(selector: str, path: str, fit: str = 'cover') -> None:
        photo = page.locator(selector)
        photo.scroll_into_view_if_needed()
        expect(photo).to_have_attribute('src', path)
        expect(photo).to_be_visible()
        expect(photo).to_be_in_viewport()
        expect(photo).to_have_css('object-fit', fit)
        page.wait_for_function(
            'selector => { const img = document.querySelector(selector); '
            'return img?.complete && img.naturalWidth > 0 && img.naturalHeight > 0; }',
            arg=selector,
        )
        assert photo.get_attribute('alt')

    check_photo('#about img', '/static/images/about/about-architecture-main.png')
    for section in ('scenarios', 'services'):
        options = page.locator(f'#{section} button[aria-pressed]')
        expect(options).to_have_count(4 if section == 'scenarios' else 6)
        for index, item in enumerate(props[section]):
            options.nth(index).tap()
            expect(options.nth(index)).to_have_attribute('aria-pressed', 'true')
            panel = f'#{section}-detail article:not([aria-hidden="true"])'
            expect(page.locator(panel).get_by_role('heading', name=item['name'], exact=True)).to_be_visible()
            check_photo(f'{panel} img', item['image_path'])

    expect(page.locator('#territory svg[data-asset-key="territory-map-background"]')).to_be_visible()
    expect(page.get_by_role('button', name=re.compile('^На схеме:'))).to_have_count(10)
    for point in props['territory_points']:
        page.get_by_role('button', name=f"На схеме: {point['name']}", exact=True).tap()
        expect(page.locator('#territory-point-title')).to_have_text(point['name'])
        check_photo('#territory-detail img', point['image_path'])

    expect(page.locator('#gallery img')).to_have_count(5)
    for image in props['gallery_images']:
        path = image['image_path']
        check_photo(f'#gallery img[src="{path}"]', path)

    opener = page.get_by_role('button', name=re.compile('^Открыть кадр:')).first
    opener.tap()
    dialog = page.get_by_role('dialog', name='Просмотр галереи')
    expect(dialog).to_be_in_viewport()
    for image in props['gallery_images']:
        check_photo('dialog[open] img', image['image_path'], fit='contain')
        page.keyboard.press('ArrowRight')
    if width == 390:
        stage = dialog.locator('.viewer__stage')
        stage.evaluate('''el => {
            const touch = (clientX) => new Touch({ identifier: 0, target: el, clientX, clientY: 200 });
            el.dispatchEvent(new TouchEvent('touchstart', { touches: [touch(220)], bubbles: true }));
            el.dispatchEvent(new TouchEvent('touchend', { changedTouches: [touch(100)], bubbles: true }));
        }''')
        check_photo('dialog[open] img', props['gallery_images'][1]['image_path'], fit='contain')
    page.keyboard.press('Escape')
    expect(dialog).not_to_be_visible()
    expect(opener).to_be_focused()
    assert page.evaluate('document.documentElement.scrollWidth === document.documentElement.clientWidth')


def test_prices_empty_catalog_and_hero_focus(page: Page, site: str) -> None:
    with ThreadPoolExecutor(max_workers=1) as worker:
        worker.submit(Cabin.objects.filter(slug='barnhouse').update, price_from=0).result()
        worker.submit(Cabin.objects.filter(slug='lake-house').update, price_from=None).result()
        worker.submit(Service.objects.filter(slug='banya').update, price=None, price_type='free').result()
    page.goto(f'{site}/cabins/')
    page.get_by_label('Сортировка').select_option('price')
    cards = page.locator('#catalog article')
    expect(cards.first.get_by_role('heading')).to_have_text('Барнхаус')
    expect(cards.last.get_by_text('Цена по запросу')).to_be_visible()
    cards.first.get_by_role('link', name='Барнхаус', exact=True).click()
    expect(page.locator('.show-services article').filter(has_text='Баня')).to_contain_text('Бесплатно')
    expect(page.locator('.show-services article').filter(has_text='Купель-чан')).to_contain_text('₽ / час')

    with ThreadPoolExecutor(max_workers=1) as worker:
        worker.submit(Cabin.objects.all().update, is_published=False).result()
    page.goto(f'{site}/cabins/')
    expect(page.get_by_text('Домики пока не опубликованы.')).to_be_visible()
    expect(page.get_by_text('Ничего не найдено')).to_be_visible()

    page.emulate_media(reduced_motion='no-preference')
    page.goto(site)
    choose = page.get_by_role('link', name='Выбрать домик')
    choose.focus()
    expect(choose).to_be_focused()
    expect(choose).to_be_in_viewport()
    expect(choose).to_have_css('outline-width', '2px')
    choose.press('Enter')
    expect(page.locator('#cabins')).to_be_in_viewport()


def test_hero_reversible_scroll(page: Page, site: str) -> None:
    page.set_viewport_size({'width': 1440, 'height': 900})
    page.emulate_media(reduced_motion='no-preference')
    page.goto(site)
    expect(page.locator('.hero img')).to_have_count(3)
    page.wait_for_function("[...document.querySelectorAll('.hero img')].every(img => img.naturalWidth > 0)")

    def seek(progress: float) -> list[float]:
        return page.locator('.hero').evaluate("""async (hero, progress) => {
            const stage = hero.querySelector('.hero__stage');
            const rect = hero.getBoundingClientRect();
            const range = rect.height - stage.offsetHeight;
            scrollTo({top: scrollY + rect.top + range * progress, behavior: 'instant'});
            for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame);
            const layers = hero.querySelectorAll('.hero__photo, .hero__intro, .hero__line');
            return [...layers].map(layer => Number(getComputedStyle(layer).opacity));
        }""", progress)

    actions = page.locator('.hero__actions')
    stops = (0, .25, .5, .7, .75, .9, 1)
    forward = {}
    for progress in stops:
        forward[progress] = seek(progress)
        expect(actions).to_have_js_property('inert', progress != 0)
    assert forward[0] == [1, 0, 0, 1, 0, 0]
    assert 0 < forward[.25][1] < 1
    assert forward[.5] == [1, 1, 0, 0, 1, 0]
    assert 0 < forward[.7][2] < 1
    assert forward[.9] == forward[1] == [1, 1, 1, 0, 0, 1]
    for progress in reversed(stops):
        assert forward[progress] == seek(progress)
        expect(actions).to_have_js_property('inert', progress != 0)


@pytest.mark.parametrize('width', [320, 390, 768, 1024, 1440])
def test_smooth_hero_fragments(page: Page, site: str, width: int) -> None:
    page.set_viewport_size({'width': width, 'height': 900})
    page.emulate_media(reduced_motion='no-preference')
    for fragment in ('cabins', 'territory'):
        page.goto(site)
        link = page.locator(f'.hero a[href="#{fragment}"]')
        link.focus()
        expect(link).to_have_css('outline-width', '2px')
        page.evaluate('''() => {
            window.heroScrollPositions = [];
            window.addEventListener('scroll', () => window.heroScrollPositions.push(scrollY));
        }''')
        link.press('Enter')
        expect(page).to_have_url(f'{site}/#{fragment}')
        expect(page.locator(f'#{fragment}')).to_be_focused()
        page.wait_for_function('''id => {
            const inset = parseFloat(getComputedStyle(document.documentElement).scrollPaddingBlockStart);
            return Math.abs(document.getElementById(id).getBoundingClientRect().top - inset) <= 1;
        }''', arg=fragment)
        assert page.evaluate('''() => {
            const stickyDistance = document.querySelector('.hero').offsetHeight
                - document.querySelector('.hero__stage').offsetHeight;
            return heroScrollPositions.filter(y => 0 < y && y < stickyDistance).length > 1
                && document.querySelector('.hero__photo--lake').style.opacity === '1';
        }''')
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
        page.go_back()
        page.wait_for_function('scrollY === 0')
        page.go_forward()
        expect(page.locator(f'#{fragment}')).to_be_in_viewport()


def test_interrupted_anchor_scroll(page: Page, site: str) -> None:
    page.emulate_media(reduced_motion='no-preference')
    page.goto(site)
    link = page.locator('.hero__button')
    assert link.evaluate('''async link => {
        link.click();
        for (let i = 0; i < 60; i++) {
            await new Promise(requestAnimationFrame);
            if (scrollY > 0) {
                history.back();
                return true;
            }
        }
        return false;
    }''')
    expect(page).to_have_url(f'{site}/')
    page.wait_for_function('scrollY === 0')
    page.go_forward()
    expect(page.locator('#cabins')).to_be_in_viewport()

    page.goto(site)
    page.get_by_role('link', name='Смотреть территорию').click()
    page.wait_for_function('scrollY > 100')
    page.mouse.move(200, 400)
    page.mouse.wheel(0, -1200)
    page.wait_for_function('''async () => {
        const start = scrollY;
        if (start >= document.querySelector('.hero').offsetHeight) return false;
        for (let i = 0; i < 6; i++) await new Promise(requestAnimationFrame);
        return scrollY <= start;
    }''')
    page.mouse.wheel(0, -1200)
    page.wait_for_function('scrollY === 0')


def test_fragment_navigation_between_pages(page: Page, site: str) -> None:
    page.goto(f'{site}/cabins/')
    page.keyboard.press('Tab')
    skip = page.get_by_role('link', name='К содержанию')
    expect(skip).to_be_focused()
    skip.press('Enter')
    expect(page.locator('#content')).to_be_focused()
    page.get_by_role('button', name='Меню').tap()
    page.get_by_role('link', name='Каталог', exact=True).tap()
    expect(page.locator('#catalog')).to_be_in_viewport()
    page.locator('#catalog h3 a').filter(has_text='Барнхаус').tap()
    page.get_by_role('button', name='Меню').tap()
    page.get_by_role('navigation').get_by_role('link', name='Оставить заявку').tap()
    expect(page).to_have_url(f'{site}/?cabin=barnhouse#booking')
    expect(page.locator('#booking')).to_be_in_viewport()
    expect(page.get_by_label('Домик', exact=True)).to_have_value('barnhouse')
    page.go_back()
    expect(page.get_by_role('heading', name='Барнхаус', exact=True)).to_be_visible()
    page.go_forward()
    expect(page.locator('#booking')).to_be_in_viewport()
    for fragment in ('gallery', 'faq', 'booking'):
        page.goto(f'{site}/#{fragment}')
        expect(page.locator(f'#{fragment}')).to_be_in_viewport()
    expect(page.locator('[data-reveal-state]')).to_have_count(0)


def test_reveal_once_and_dynamic_catalog_cards(page: Page, site: str) -> None:
    page.emulate_media(reduced_motion='no-preference')
    page.goto(site)
    heading = page.locator('#about-title')
    expect(heading).to_have_attribute('data-reveal-state', 'pending')
    expect(heading).to_have_css('opacity', '0')
    heading.evaluate('element => element.scrollIntoView()')
    expect(heading).to_have_attribute('data-reveal-state', 'entering')
    expect(heading).to_have_css('opacity', '1')
    page.evaluate('scrollTo(0, 0)')
    heading.evaluate('element => element.scrollIntoView()')
    expect(heading).to_have_css('animation-name', 'none')

    question = page.locator('#faq button').first
    question.focus()
    expect(question).to_be_focused()
    expect(page.locator('.faq__items')).to_have_css('opacity', '1')
    question.press('Enter')
    expect(question).to_have_attribute('aria-expanded', 'true')

    page.goto(f'{site}/cabins/')
    guests = page.get_by_label('Гости', exact=True)
    guests.evaluate("select => { select.value = '6'; select.dispatchEvent(new Event('change')); }")
    cards = page.locator('#catalog article')
    expect(cards).to_have_count(1)
    guests.evaluate("select => { select.value = 'all'; select.dispatchEvent(new Event('change')); }")
    expect(cards).to_have_count(6)
    expect(cards.first).to_have_attribute('data-reveal-state', 'pending')
    cards.first.evaluate('element => element.scrollIntoView()')
    expect(cards.first).to_have_attribute('data-reveal-state', 'entering')
    page.emulate_media(reduced_motion='reduce')
    expect(cards.first).to_have_css('opacity', '1')
    expect(cards.first).to_have_css('animation-name', 'none')
    expect(cards.last).to_have_css('opacity', '1')


def test_reveal_is_visible_without_observer(page: Page, site: str) -> None:
    page.emulate_media(reduced_motion='no-preference')
    page.add_init_script('window.IntersectionObserver = undefined')
    page.goto(site)
    expect(page.locator('#about-title')).to_have_css('opacity', '1')
    expect(page.locator('.booking__form')).to_have_css('opacity', '1')
    expect(page.locator('[data-reveal-state]')).to_have_count(0)


def test_admin_theme_and_content(page: Page, site: str) -> None:
    with ThreadPoolExecutor(max_workers=1) as worker:
        worker.submit(BookingRequest.objects.create, name='Синтетическая заявка QA', phone='+1 202-555-0100',
                      guests=2, consent=True).result()
    page.set_viewport_size({'width': 1440, 'height': 900})
    page.emulate_media(color_scheme='light')
    response = page.goto(f'{site}/admin/')
    assert response and urlsplit(page.url).path == '/admin/login/'
    page.locator('#id_username').fill('qa-admin')
    page.locator('#id_password').fill('local-qa-only')
    page.locator('input[type=submit]').click()
    expect(page).to_have_url(f'{site}/admin/')
    expect(page.locator('link[href$="tish_admin.css"]')).to_be_attached()
    html = page.locator('html')
    expect(html).to_have_attribute('data-theme', 'auto')
    toggle = page.locator('button.theme-toggle:visible')
    colors = {}
    for theme in ('dark', 'light', 'auto'):
        toggle.click()
        expect(html).to_have_attribute('data-theme', theme)
        page.reload()
        expect(html).to_have_attribute('data-theme', theme)
        colors[theme] = page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor')
    assert colors['auto'] == colors['light'] != colors['dark']
    page.emulate_media(color_scheme='dark')
    expect(page.locator('body')).to_have_css('background-color', colors['dark'])

    for model in (Cabin, GalleryImage, TerritoryPoint, StayScenario, Service, FAQItem, BookingRequest):
        name = model._meta.model_name
        response = page.goto(f'{site}/admin/tish/{name}/')
        assert response and response.status == 200
        page.locator('#result_list tbody th a').first.click()
        expect(page.locator(f'#{name}_form')).to_be_visible()
        if model is Cabin:
            page.locator('#id_short_description').fill('Проверка формы Django Admin')
            page.locator('input[name=_save]').click()
            expect(page.locator('.messagelist .success')).to_be_visible()
        if model is BookingRequest:
            page.locator('#id_status').select_option('contacted')
            page.locator('input[name=_save]').click()
            expect(page.locator('.messagelist .success')).to_be_visible()
            with ThreadPoolExecutor(max_workers=1) as worker:
                assert worker.submit(BookingRequest.objects.get).result().status == BookingRequest.Status.CONTACTED

    with ThreadPoolExecutor(max_workers=1) as worker:
        cover = worker.submit(CabinImage.objects.get, asset_key='cabin-a-frame-cover').result()
    replacement = '/static/images/cabins/cabin-barnhouse-cover.png'
    page.goto(f'{site}/admin/tish/cabinimage/{cover.pk}/change/')
    page.locator('#id_file_path').fill(replacement)
    page.locator('input[name=_save]').click()
    expect(page.locator('.messagelist .success')).to_be_visible()
    page.goto(f'{site}/cabins/a-frame/')
    photo = page.locator('.gallery-slot--wide').get_by_role('img', name='Экстерьер домика «А-фрейм»')
    photo.scroll_into_view_if_needed()
    expect(photo).to_have_attribute('src', replacement)
    assert photo.evaluate('img => img.complete && img.naturalWidth > 0')
