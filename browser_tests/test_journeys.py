from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from django.core.management import call_command
from playwright.sync_api import Browser, Page, Response, expect, sync_playwright

from tish.models import BookingRequest, Cabin, FAQItem, GalleryImage, Service, StayScenario, TerritoryPoint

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
    for path, title in (
        ('/cabins/missing-demo-cabin/', 'Кажется, этот домик исчез.'),
        ('/missing-demo-page/', 'Страница не найдена.'),
    ):
        response = page.goto(f'{site}{path}')
        assert response and response.status == 404
        expect(page.get_by_role('heading', name=title)).to_be_visible()
        expect(page.get_by_role('link', name='Вернуться в каталог')).to_have_attribute('href', '/cabins/')
    response = page.goto(f'{site}/admin/')
    assert response and urlsplit(page.url).path == '/admin/login/'


def test_booking_from_selected_cabin(page: Page, site: str) -> None:
    page.goto(site)
    page.get_by_role('link', name='Выбрать домик').tap()
    expect(page).to_have_url(f'{site}/#cabins')
    wheel = page.get_by_role('region', name='Выбор домика')
    wheel.get_by_role('button', name='Барнхаус').tap()
    expect(wheel.get_by_role('button', name='Барнхаус')).to_have_attribute('aria-pressed', 'true')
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
    for path in paths:
        response = page.goto(f'{site}{path}')
        assert response and response.status == 200
        expect(page.locator('h1')).to_be_visible()
        page.evaluate('document.fonts.ready.then(() => true)')
        overflow = page.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
        assert overflow <= 0, f'{width}px {path}: {overflow}px overflow'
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
    wheel = page.get_by_role('region', name='Выбор домика')
    wheel.press('ArrowDown')
    expect(wheel.get_by_role('button', name='Барнхаус')).to_have_attribute('aria-pressed', 'true')

    for section in ('scenarios', 'services'):
        options = page.locator(f'#{section}').get_by_role('button')
        options.first.press('ArrowDown')
        expect(options.nth(1)).to_be_focused()
        expect(options.nth(1)).to_have_attribute('aria-pressed', 'true')
    expect(page.locator('#scenarios-detail').get_by_role('link').first).to_have_attribute('href', re.compile(r'^/cabins/'))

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
    assert page.locator('.hero__sticky').evaluate('(el) => getComputedStyle(el).position') != 'sticky'
    assert not page.locator('a[href="#"]').count()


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
    expect(page.locator('.hero__message')).to_have_css('opacity', '1')
    choose.press('Enter')
    expect(page.locator('#cabins')).to_be_in_viewport()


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
