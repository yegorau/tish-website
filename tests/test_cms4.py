"""CMS 4 — приёмка управления сайтом владельцем через Django Admin.

Все сценарии выполняются через HTTP-запросы к стандартной Django Admin
(точно так же, как их делал бы владелец глэмпинга без программирования)
и через публичные страницы. pytest-django использует отдельную тестовую
SQLite-базу, MEDIA_ROOT перенаправляется во временную директорию:
реальные данные и файлы не затрагиваются.
"""

import io
import json
import os

import pytest
from django.contrib.auth.models import Group, Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse
from PIL import Image

from tish.models import (
    Amenity,
    BookingRequest,
    Cabin,
    CabinImage,
    CabinType,
    FAQItem,
    GalleryImage,
    PageContent,
    Service,
    SiteSettings,
    StayScenario,
    TerritoryPoint,
)

INERTIA = {'HTTP_X_INERTIA': 'true'}


# ---------- Помощники ----------


def image_bytes(fmt: str = 'PNG', size: tuple[int, int] = (8, 8), color=(57, 77, 64)) -> bytes:
    buffer = io.BytesIO()
    Image.new('RGB', size, color).save(buffer, format=fmt)
    return buffer.getvalue()


def noisy_png_bytes(size: tuple[int, int] = (96, 96)) -> bytes:
    buffer = io.BytesIO()
    Image.frombytes('RGB', size, os.urandom(size[0] * size[1] * 3)).save(buffer, format='PNG')
    return buffer.getvalue()


def png_upload(name: str = 'photo.png', **kwargs) -> SimpleUploadedFile:
    return SimpleUploadedFile(name, image_bytes(**kwargs), content_type='image/png')


def props(client: Client, url: str) -> dict:
    return client.get(url, **INERTIA).json()['props']


def admin_post(client: Client, url: str, data: dict) -> object:
    return client.post(url, data, follow=False)


def cabin_form_data(cabin: Cabin, **overrides) -> dict:
    """Полный набор полей формы домика в Admin (для повторной отправки).

    Включает поля ManagementForm inline-изображений — без них Admin
    отклоняет любое сохранение домика.
    """
    data = {
        'images-TOTAL_FORMS': '0',
        'images-INITIAL_FORMS': '0',
        'images-MIN_NUM_FORMS': '0',
        'images-MAX_NUM_FORMS': '0',
        'name': cabin.name,
        'slug': cabin.slug,
        'cabin_type': str(cabin.cabin_type_id),
        'max_guests': str(cabin.max_guests),
        'area_sqm': '' if cabin.area_sqm is None else str(cabin.area_sqm),
        'price_from': '' if cabin.price_from is None else str(cabin.price_from),
        'short_description': cabin.short_description,
        'description': cabin.description,
        'meta_title': cabin.meta_title,
        'meta_description': cabin.meta_description,
        'sort_order': str(cabin.sort_order),
        'amenities': [str(pk) for pk in cabin.amenities.values_list('pk', flat=True)],
    }
    if cabin.is_published:
        data['is_published'] = 'on'
    if cabin.price_is_demo:
        data['price_is_demo'] = 'on'
    data.update(overrides)
    # None в overrides означает «убрать чекбокс из POST».
    return {key: value for key, value in data.items() if value is not None}


@pytest.fixture
def media_root(tmp_path, settings) -> object:
    root = tmp_path / 'media'
    settings.MEDIA_ROOT = root
    return root


@pytest.fixture
def cabin_type(db, admin_client) -> CabinType:
    response = admin_client.post(
        reverse('admin:tish_cabintype_add'),
        {'name': 'Тестовый тип', 'slug': 'test-type', 'is_published': 'on', 'sort_order': '0'},
    )
    assert response.status_code == 302
    return CabinType.objects.get(slug='test-type')


@pytest.fixture
def amenity(db, admin_client) -> Amenity:
    response = admin_client.post(
        reverse('admin:tish_amenity_add'),
        {'name': 'Тестовое удобство', 'slug': 'test-amenity', 'icon': 'wifi',
         'is_published': 'on', 'sort_order': '0'},
    )
    assert response.status_code == 302
    return Amenity.objects.get(slug='test-amenity')


@pytest.fixture
def demo(db) -> None:
    from django.core.management import call_command

    call_command('seed_demo', verbosity=0)


# ---------- Раздел 3: полный жизненный цикл домика ----------


@pytest.mark.django_db
class TestCabinLifecycle:
    def _create_cabin_via_admin(self, admin_client) -> Cabin:
        response = admin_client.post(
            reverse('admin:tish_cabin_add'),
            {
                'images-TOTAL_FORMS': '0',
                'images-INITIAL_FORMS': '0',
                'images-MIN_NUM_FORMS': '0',
                'images-MAX_NUM_FORMS': '0',
                'name': 'Тестовый домик',
                'slug': 'test-cabin',
                'cabin_type': str(CabinType.objects.get(slug='test-type').pk),
                'max_guests': '3',
                'area_sqm': '40',
                'price_from': '12345.00',
                'price_is_demo': 'on',
                'short_description': 'Краткое описание тестового домика.',
                'description': 'Развёрнутое описание тестового домика.',
                'meta_title': 'SEO тестового домика',
                'meta_description': 'SEO описание тестового домика',
                'is_published': 'on',
                'sort_order': '0',
                'amenities': [str(Amenity.objects.get(slug='test-amenity').pk)],
            },
        )
        assert response.status_code == 302, response.content.decode()[:500]
        return Cabin.objects.get(slug='test-cabin')

    def test_create_via_admin_and_publish(
        self, client, admin_client, cabin_type, amenity
    ) -> None:
        cabin = self._create_cabin_via_admin(admin_client)
        assert cabin.is_published
        assert cabin.price_from is not None
        assert list(cabin.amenities.values_list('slug', flat=True)) == ['test-amenity']
        assert cabin.meta_title == 'SEO тестового домика'

        home = props(client, '/')
        slugs = [card['slug'] for card in home['cabins']]
        assert 'test-cabin' in slugs  # колесо и форма используют тот же пропс cabins
        card = next(card for card in home['cabins'] if card['slug'] == 'test-cabin')
        assert card['price_from'] == '12345.00'
        assert card['amenities'][0]['slug'] == 'test-amenity'

        catalog = props(client, '/cabins/')
        assert 'test-cabin' in [card['slug'] for card in catalog['cabins']]

        detail = props(client, '/cabins/test-cabin/')
        assert detail['cabin']['description'] == 'Развёрнутое описание тестового домика.'

    def test_add_cover_photo_and_terrpoint_via_admin(
        self, client, admin_client, cabin_type, amenity, media_root
    ) -> None:
        cabin = self._create_cabin_via_admin(admin_client)
        response = admin_client.post(
            reverse('admin:tish_cabinimage_add'),
            {
                'cabin': str(cabin.pk),
                'asset_key': 'test-cabin-cover',
                'category': 'exterior',
                'is_cover': 'on',
                'sort_order': '0',
                'alt': 'Тестовая обложка',
                'file_path': '',
                'image': png_upload(),
            },
        )
        assert response.status_code == 302, response.content.decode()[:800]
        image = CabinImage.objects.get(asset_key='test-cabin-cover')
        assert image.is_cover

        home = props(client, '/')
        card = next(card for card in home['cabins'] if card['slug'] == 'test-cabin')
        assert card['cover']['file_path'].startswith('/media/cabins/')
        assert card['cover']['alt'] == 'Тестовая обложка'
        detail = props(client, '/cabins/test-cabin/')
        assert detail['cabin']['images'][0]['file_path'].startswith('/media/cabins/')

        # Точка территории не создаётся автоматически — её добавляет владелец.
        response = admin_client.post(
            reverse('admin:tish_territorypoint_add'),
            {
                'name': 'Тестовый домик',
                'slug': 'test-cabin',
                'point_type': 'cabin',
                'is_published': 'on',
                'sort_order': '0',
                'short_description': 'Точка тестового домика.',
                'x_percent': '42.00',
                'y_percent': '24.00',
                'cabin': str(cabin.pk),
                'service': '',
                'asset_key': '',
            },
        )
        assert response.status_code == 302, response.content.decode()[:800]
        point = TerritoryPoint.objects.get(slug='test-cabin')
        data = next(p for p in props(client, '/')['territory_points'] if p['slug'] == 'test-cabin')
        assert data['x_percent'] == 42.0 and data['y_percent'] == 24.0
        assert data['cabin']['url'] == '/cabins/test-cabin/'
        assert data['image_path'] == card['cover']['file_path']

    def test_edit_name_price_description_photo(
        self, client, admin_client, cabin_type, amenity, media_root
    ) -> None:
        cabin = self._create_cabin_via_admin(admin_client)
        admin_client.post(
            reverse('admin:tish_cabinimage_add'),
            {'cabin': str(cabin.pk), 'asset_key': 'test-cabin-cover', 'category': 'exterior',
             'is_cover': 'on', 'sort_order': '0', 'alt': 'Обложка 1', 'file_path': '',
             'image': png_upload('first.png')},
        )
        cabin.refresh_from_db()

        response = admin_client.post(
            reverse('admin:tish_cabin_change', args=[cabin.pk]),
            cabin_form_data(cabin, name='Домик переименован', price_from='9999.00',
                            description='Новое развёрнутое описание.'),
        )
        assert response.status_code == 302

        # Замена фотографии: новый файл, alt обновлён.
        image = CabinImage.objects.get(asset_key='test-cabin-cover')
        response = admin_client.post(
            reverse('admin:tish_cabinimage_change', args=[image.pk]),
            {'cabin': str(cabin.pk), 'asset_key': 'test-cabin-cover', 'category': 'exterior',
             'is_cover': 'on', 'sort_order': '0', 'alt': 'Обложка 2',
             'file_path': '', 'image': png_upload('second.png', color=(200, 30, 30))},
        )
        assert response.status_code == 302

        home = props(client, '/')
        card = next(card for card in home['cabins'] if card['slug'] == 'test-cabin')
        assert card['name'] == 'Домик переименован'
        assert card['price_from'] == '9999.00'
        assert card['cover']['alt'] == 'Обложка 2'
        old_path = CabinImage.objects.get(pk=image.pk).image.name
        assert card['cover']['file_path'] == f'/media/{old_path}'
        detail = props(client, '/cabins/test-cabin/')
        assert detail['cabin']['description'] == 'Новое развёрнутое описание.'

    def test_unpublish_hides_everywhere_and_detail_404(
        self, client, admin_client, cabin_type, amenity
    ) -> None:
        cabin = self._create_cabin_via_admin(admin_client)
        cabin.refresh_from_db()
        response = admin_client.post(
            reverse('admin:tish_cabin_change', args=[cabin.pk]),
            cabin_form_data(cabin, is_published=None),
        )
        assert response.status_code == 302
        cabin.refresh_from_db()
        assert not cabin.is_published

        home = props(client, '/')
        assert 'test-cabin' not in [card['slug'] for card in home['cabins']]
        assert 'test-cabin' not in json.dumps(home, ensure_ascii=False)
        catalog = props(client, '/cabins/')
        assert 'test-cabin' not in [card['slug'] for card in catalog['cabins']]
        assert client.get('/cabins/test-cabin/').status_code == 404

    def test_republish_restores_without_code_change(
        self, client, admin_client, cabin_type, amenity
    ) -> None:
        cabin = self._create_cabin_via_admin(admin_client)
        cabin.refresh_from_db()
        admin_client.post(
            reverse('admin:tish_cabin_change', args=[cabin.pk]),
            cabin_form_data(cabin, is_published=None),
        )
        admin_client.post(
            reverse('admin:tish_cabin_change', args=[cabin.pk]),
            cabin_form_data(Cabin.objects.get(pk=cabin.pk), is_published='on'),
        )
        home = props(client, '/')
        assert 'test-cabin' in [card['slug'] for card in home['cabins']]
        assert client.get('/cabins/test-cabin/').status_code == 200

    def test_delete_without_bookings_via_admin(
        self, client, admin_client, cabin_type, amenity
    ) -> None:
        cabin = self._create_cabin_via_admin(admin_client)
        response = admin_client.post(
            reverse('admin:tish_cabin_delete', args=[cabin.pk]), {'post': 'yes'}
        )
        assert response.status_code == 302
        assert not Cabin.objects.filter(pk=cabin.pk).exists()
        assert 'test-cabin' not in json.dumps(props(client, '/'), ensure_ascii=False)

    def test_delete_with_bookings_blocked_with_message(
        self, client, admin_client, cabin_type, amenity
    ) -> None:
        cabin = self._create_cabin_via_admin(admin_client)
        BookingRequest.objects.create(
            name='Гость тест', phone='+79000000000', cabin=cabin, guests=2, consent=True
        )
        response = admin_client.post(
            reverse('admin:tish_cabin_delete', args=[cabin.pk]), {'post': 'yes'}
        )
        assert response.status_code == 302
        assert response.url == reverse('admin:tish_cabin_change', args=[cabin.pk])
        assert Cabin.objects.filter(pk=cabin.pk).exists()

    def test_bulk_delete_skips_booked_cabin(
        self, client, admin_client, cabin_type, amenity
    ) -> None:
        booked = self._create_cabin_via_admin(admin_client)
        free_cabin = Cabin.objects.create(
            name='Свободный домик', slug='free-cabin',
            cabin_type=CabinType.objects.get(slug='test-type'), max_guests=2,
        )
        BookingRequest.objects.create(
            name='Гость тест', phone='+79000000000', cabin=booked, guests=1, consent=True
        )
        response = admin_client.post(
            reverse('admin:tish_cabin_changelist'),
            {'action': 'delete_selected', '_selected_action': [booked.pk, free_cabin.pk], 'post': 'yes'},
        )
        assert response.status_code == 302
        assert Cabin.objects.filter(pk=booked.pk).exists()
        assert not Cabin.objects.filter(pk=free_cabin.pk).exists()

    def test_booking_history_survives_unpublished_cabin(
        self, client, admin_client, cabin_type, amenity
    ) -> None:
        cabin = self._create_cabin_via_admin(admin_client)
        response = client.post('/booking/request/', {
            'name': 'Гость истории', 'phone': '+79001112233', 'cabin': 'test-cabin',
            'guests': '2', 'consent': '1',
        })
        assert response.status_code == 303
        booking = BookingRequest.objects.get(name='Гость истории')

        cabin.refresh_from_db()
        admin_client.post(
            reverse('admin:tish_cabin_change', args=[cabin.pk]),
            cabin_form_data(cabin, is_published=None),
        )
        assert client.get('/cabins/test-cabin/').status_code == 404
        booking.refresh_from_db()
        assert booking.cabin is not None  # SET_NULL не срабатывает при скрытии

        change = admin_client.get(
            reverse('admin:tish_bookingrequest_change', args=[booking.pk])
        )
        assert change.status_code == 200
        content = change.content.decode()
        assert 'Гость истории' in content and '+79001112233' in content

    def test_hidden_cabin_type_hides_cabin(
        self, client, admin_client, cabin_type, amenity
    ) -> None:
        self._create_cabin_via_admin(admin_client)
        response = admin_client.post(
            reverse('admin:tish_cabintype_change', args=[cabin_type.pk]),
            {'name': cabin_type.name, 'slug': cabin_type.slug, 'sort_order': '0'},
        )
        assert response.status_code == 302
        home = props(client, '/')
        assert 'test-cabin' not in [card['slug'] for card in home['cabins']]
        assert client.get('/cabins/test-cabin/').status_code == 404


# ---------- Раздел 4: управление фотографиями ----------


@pytest.mark.django_db
class TestImageManagement:
    def test_service_upload_preview_priority(self, client, admin_client, media_root) -> None:
        response = admin_client.post(
            reverse('admin:tish_service_add'),
            {'name': 'Тестовая услуга', 'slug': 'test-service', 'is_published': 'on',
             'sort_order': '0', 'description': 'Описание услуги', 'price': '1500.00',
             'price_type': 'fixed', 'image_key': 'service-test',
             'image_path': '/static/images/services/test.webp',
             'image': png_upload('service.png')},
        )
        assert response.status_code == 302, response.content.decode()[:800]
        service = Service.objects.get(slug='test-service')
        assert service.image.name.startswith('services/')

        change = admin_client.get(reverse('admin:tish_service_change', args=[service.pk]))
        html = change.content.decode()
        assert '<img' in html and service.image.url in html  # предпросмотр в Admin

        data = next(s for s in props(client, '/')['services'] if s['slug'] == 'test-service')
        assert data['image_path'] == service.image.url  # загруженный файл важнее image_path
        assert data['image_path'].startswith('/media/services/')

    def test_scenario_upload_shown_on_cabin_detail(
        self, client, admin_client, cabin_type, media_root
    ) -> None:
        cabin = Cabin.objects.create(
            name='Домик сценария', slug='scenario-cabin',
            cabin_type=cabin_type, max_guests=2, is_published=True,
        )
        response = admin_client.post(
            reverse('admin:tish_stayscenario_add'),
            {'name': 'Тестовый сценарий', 'slug': 'test-scenario', 'is_published': 'on',
             'sort_order': '0', 'short_description': 'Кратко', 'description': 'Подробно',
             'image_key': 'scenario-test', 'image_path': '/static/images/scenarios/test.webp',
             'image': png_upload('scenario.png'), 'cabins': [str(cabin.pk)], 'services': []},
        )
        assert response.status_code == 302, response.content.decode()[:800]
        scenario = StayScenario.objects.get(slug='test-scenario')
        detail = props(client, f'/cabins/{cabin.slug}/')
        item = next(s for s in detail['cabin']['scenarios'] if s['slug'] == 'test-scenario')
        assert item['image_path'] == scenario.image.url

    def test_gallery_upload_and_fallback(self, client, admin_client, media_root) -> None:
        response = admin_client.post(
            reverse('admin:tish_galleryimage_add'),
            {'title': 'Тестовый кадр', 'layout_variant': 'wide', 'is_published': 'on',
             'sort_order': '0', 'caption': 'Подпись', 'alt_text': 'Alt тест',
             'image_key': 'gallery-test', 'image_path': '', 'image': png_upload()},
        )
        assert response.status_code == 302
        frame = GalleryImage.objects.get(image_key='gallery-test')
        data = next(g for g in props(client, '/')['gallery_images'] if g['id'] == frame.pk)
        assert data['image_path'] == frame.image.url
        assert data['layout_variant'] == 'wide'

        # Fallback: без загрузки используется image_path, при пустом пути — "".
        frame.image = None
        frame.image_path = '/static/images/gallery/test.webp'
        frame.save()
        data = next(g for g in props(client, '/')['gallery_images'] if g['id'] == frame.pk)
        assert data['image_path'] == '/static/images/gallery/test.webp'
        frame.image_path = ''
        frame.save()
        data = next(g for g in props(client, '/')['gallery_images'] if g['id'] == frame.pk)
        assert data['image_path'] == ''

    def test_territory_upload_highest_priority(self, client, admin_client, media_root) -> None:
        response = admin_client.post(
            reverse('admin:tish_territorypoint_add'),
            {'name': 'Тестовая зона', 'slug': 'test-zone', 'point_type': 'campfire',
             'is_published': 'on', 'sort_order': '0', 'short_description': 'Зона отдыха',
             'x_percent': '10.00', 'y_percent': '10.00', 'asset_key': 'atmosphere-campfire'},
        )
        assert response.status_code == 302
        point = TerritoryPoint.objects.get(slug='test-zone')
        data = next(p for p in props(client, '/')['territory_points'] if p['slug'] == 'test-zone')
        assert data['image_path'] == '/static/images/atmosphere/atmosphere-campfire.png'

        admin_client.post(
            reverse('admin:tish_territorypoint_change', args=[point.pk]),
            {'name': point.name, 'slug': point.slug, 'point_type': 'campfire',
             'is_published': 'on', 'sort_order': '0', 'short_description': point.short_description,
             'x_percent': '10.00', 'y_percent': '10.00', 'asset_key': 'atmosphere-campfire',
             'image': png_upload()},
        )
        point.refresh_from_db()
        data = next(p for p in props(client, '/')['territory_points'] if p['slug'] == 'test-zone')
        assert data['image_path'] == point.image.url

    def test_logo_and_favicon_upload(self, client, admin_client, media_root) -> None:
        site = SiteSettings.get_solo()
        response = admin_client.post(
            reverse('admin:tish_sitesettings_change', args=[site.pk]),
            {'key': SiteSettings.KEY, 'name': 'ТИШЬ QA', 'slogan': site.slogan,
             'description': site.description, 'phone': site.phone, 'email': site.email,
             'address': site.address, 'telegram': site.telegram, 'whatsapp': site.whatsapp,
             'meta_title': site.meta_title, 'meta_description': site.meta_description,
             'enable_about': 'on', 'enable_scenarios': 'on', 'enable_services': 'on',
             'enable_territory': 'on', 'enable_gallery': 'on', 'enable_faq': 'on',
             'logo': png_upload('logo.png'), 'favicon': png_upload('favicon.png', size=(16, 16))},
        )
        assert response.status_code == 302, response.content.decode()[:800]
        site.refresh_from_db()
        change = admin_client.get(reverse('admin:tish_sitesettings_change', args=[site.pk]))
        html = change.content.decode()
        assert site.logo.url in html and site.favicon.url in html

        data = props(client, '/')
        assert data['site_settings']['logo_url'] == site.logo.url
        assert data['site_settings']['favicon_url'] == site.favicon.url
        html_page = client.get('/').content.decode()
        assert site.favicon.url in html_page

    @pytest.mark.parametrize('filename,payload,content_type,marker', [
        ('broken.png', 'это не изображение'.encode(), 'image/png',
         'поврежден или не является изображением'),
        ('script.svg', b'<svg xmlns="http://www.w3.org/2000/svg"></svg>', 'image/svg+xml',
         'поврежден или не является изображением'),
        ('anim.gif', image_bytes('GIF'), 'image/gif', 'не поддерживается'),
    ])
    def test_invalid_files_rejected_by_admin(
        self, admin_client, cabin_type, filename, payload, content_type, marker
    ) -> None:
        cabin = Cabin.objects.create(
            name='Домик загрузки', slug='upload-cabin', cabin_type=cabin_type, max_guests=2
        )
        response = admin_client.post(
            reverse('admin:tish_cabinimage_add'),
            {'cabin': str(cabin.pk), 'asset_key': f'bad-{filename}', 'category': 'exterior',
             'sort_order': '0', 'alt': '', 'file_path': '',
             'image': SimpleUploadedFile(filename, payload, content_type=content_type)},
        )
        assert response.status_code == 200
        assert marker in response.content.decode()
        assert not CabinImage.objects.filter(asset_key=f'bad-{filename}').exists()

    def test_size_limit_enforced(self, admin_client, cabin_type, settings) -> None:
        settings.TISH_IMAGE_MAX_UPLOAD_BYTES = 1024
        cabin = Cabin.objects.create(
            name='Домик загрузки', slug='upload-cabin', cabin_type=cabin_type, max_guests=2
        )
        response = admin_client.post(
            reverse('admin:tish_cabinimage_add'),
            {'cabin': str(cabin.pk), 'asset_key': 'too-big', 'category': 'exterior',
             'sort_order': '0', 'alt': '', 'file_path': '',
             'image': SimpleUploadedFile('big.png', noisy_png_bytes(), content_type='image/png')},
        )
        assert response.status_code == 200
        assert 'превышает допустимый' in response.content.decode()
        assert not CabinImage.objects.filter(asset_key='too-big').exists()

    def test_replacement_does_not_touch_other_objects(
        self, client, admin_client, media_root
    ) -> None:
        shared_path = '/static/images/gallery/evening.webp'
        first = GalleryImage.objects.create(
            title='Первый', image_key='g-first', image_path=shared_path, sort_order=1
        )
        second = GalleryImage.objects.create(
            title='Второй', image_key='g-second', image_path=shared_path, sort_order=2
        )
        admin_client.post(
            reverse('admin:tish_galleryimage_change', args=[first.pk]),
            {'title': 'Первый', 'layout_variant': 'standard', 'is_published': 'on',
             'sort_order': '1', 'caption': '', 'alt_text': '',
             'image_key': 'g-first', 'image_path': shared_path, 'image': png_upload('new.png')},
        )
        first.refresh_from_db()
        second.refresh_from_db()
        assert first.image.name  # новый файл назначен первому кадру
        assert not second.image  # второй кадр по-прежнему использует общий путь
        assert (media_root / first.image.name).exists()
        assert second.image_path == shared_path
        gallery = {g['id']: g for g in props(client, '/')['gallery_images']}
        assert gallery[first.pk]['image_path'] == first.image.url
        assert gallery[second.pk]['image_path'] == shared_path


# ---------- Раздел 5: управление услугами ----------


@pytest.mark.django_db
class TestServiceLifecycle:
    def test_full_cycle(self, client, admin_client, cabin_type, media_root) -> None:
        cabin = Cabin.objects.create(
            name='Домик услуги', slug='service-cabin', cabin_type=cabin_type, max_guests=2
        )
        response = admin_client.post(
            reverse('admin:tish_service_add'),
            {'name': 'Тестовая услуга', 'slug': 'cycle-service', 'is_published': 'on',
             'sort_order': '0', 'description': 'Описание', 'price': '2000.00',
             'price_type': 'per_person', 'image_key': '', 'image_path': '',
             'image': png_upload(), 'cabins': [str(cabin.pk)]},
        )
        assert response.status_code == 302
        service = Service.objects.get(slug='cycle-service')

        home = props(client, '/')
        item = next(s for s in home['services'] if s['slug'] == 'cycle-service')
        assert item['price'] == '2000.00' and item['price_type'] == 'per_person'
        detail = props(client, '/cabins/service-cabin/')
        assert 'cycle-service' in [s['slug'] for s in detail['cabin']['services']]

        # Изменение цены через Admin — другие услуги не затрагиваются.
        other = Service.objects.create(name='Другая', slug='other-service', price='500.00')
        admin_client.post(
            reverse('admin:tish_service_change', args=[service.pk]),
            {'name': service.name, 'slug': service.slug, 'is_published': 'on', 'sort_order': '0',
             'description': service.description, 'price': '3500.00', 'price_type': 'per_hour',
             'image_key': '', 'image_path': '', 'cabins': [str(cabin.pk)]},
        )
        other.refresh_from_db()
        assert str(other.price) == '500.00'
        item = next(s for s in props(client, '/')['services'] if s['slug'] == 'cycle-service')
        assert item['price'] == '3500.00' and item['price_type'] == 'per_hour'

        # Скрытие и повторная публикация.
        admin_client.post(
            reverse('admin:tish_service_change', args=[service.pk]),
            {'name': service.name, 'slug': service.slug, 'sort_order': '0',
             'description': service.description, 'price': '3500.00', 'price_type': 'per_hour',
             'image_key': '', 'image_path': '', 'cabins': [str(cabin.pk)]},
        )
        home = props(client, '/')
        assert 'cycle-service' not in [s['slug'] for s in home['services']]
        detail = props(client, '/cabins/service-cabin/')
        assert 'cycle-service' not in [s['slug'] for s in detail['cabin']['services']]

        service.refresh_from_db()
        admin_client.post(
            reverse('admin:tish_service_change', args=[service.pk]),
            {'name': service.name, 'slug': service.slug, 'is_published': 'on', 'sort_order': '0',
             'description': service.description, 'price': '3500.00', 'price_type': 'per_hour',
             'image_key': '', 'image_path': '', 'cabins': [str(cabin.pk)]},
        )
        assert 'cycle-service' in [s['slug'] for s in props(client, '/')['services']]

        # Удаление тестовой записи через Admin.
        response = admin_client.post(
            reverse('admin:tish_service_delete', args=[service.pk]), {'post': 'yes'}
        )
        assert response.status_code == 302
        assert not Service.objects.filter(pk=service.pk).exists()

    def test_scenario_links_only_published_services(self, client, admin_client, cabin_type) -> None:
        cabin = Cabin.objects.create(
            name='Домик сценария', slug='sc-cabin', cabin_type=cabin_type, max_guests=2
        )
        visible = Service.objects.create(name='Видимая', slug='visible-service')
        hidden = Service.objects.create(name='Скрытая', slug='hidden-service', is_published=False)
        scenario = StayScenario.objects.create(
            name='Связанный сценарий', slug='linked-scenario'
        )
        scenario.cabins.add(cabin)
        scenario.services.add(visible, hidden)
        data = next(s for s in props(client, '/')['scenarios'] if s['slug'] == 'linked-scenario')
        assert [s['slug'] for s in data['services']] == ['visible-service']


# ---------- Раздел 6: управление сценариями ----------


@pytest.mark.django_db
class TestScenarioLifecycle:
    def test_create_edit_hide_republish_delete(self, client, admin_client, cabin_type, media_root) -> None:
        cabin = Cabin.objects.create(
            name='Домик сценария', slug='life-cabin', cabin_type=cabin_type, max_guests=2
        )
        service = Service.objects.create(name='Услуга сценария', slug='life-service')
        response = admin_client.post(
            reverse('admin:tish_stayscenario_add'),
            {'name': 'Новый сценарий', 'slug': 'life-scenario', 'is_published': 'on',
             'sort_order': '5', 'short_description': 'Кратко о сценарии',
             'description': 'Развёрнутое описание сценария',
             'image_key': '', 'image_path': '', 'image': png_upload(),
             'cabins': [str(cabin.pk)], 'services': [str(service.pk)]},
        )
        assert response.status_code == 302, response.content.decode()[:800]
        scenario = StayScenario.objects.get(slug='life-scenario')

        # Сценарий появляется в интерактивной секции главной со связанными данными.
        # Порядок в списке определяется полем «Порядок сортировки» модели.
        earlier = StayScenario.objects.create(
            name='Ранний сценарий', slug='early-scenario', sort_order=1
        )
        slugs = [s['slug'] for s in props(client, '/')['scenarios']]
        assert slugs.index('early-scenario') < slugs.index('life-scenario')
        data = next(s for s in props(client, '/')['scenarios'] if s['slug'] == 'life-scenario')
        assert [c['slug'] for c in data['cabins']] == ['life-cabin']
        assert [s['slug'] for s in data['services']] == ['life-service']
        assert data['image_path'] == scenario.image.url

        # Сценарий без опубликованных связей остаётся в списке с пустыми связями.
        cabin.is_published = False
        cabin.save()
        service.is_published = False
        service.save()
        data = next(s for s in props(client, '/')['scenarios'] if s['slug'] == 'life-scenario')
        assert data['cabins'] == [] and data['services'] == []
        cabin.is_published = True
        cabin.save()
        service.is_published = True
        service.save()

        # Скрытие и повторная публикация.
        scenario.refresh_from_db()
        admin_client.post(
            reverse('admin:tish_stayscenario_change', args=[scenario.pk]),
            {'name': scenario.name, 'slug': scenario.slug, 'sort_order': '5',
             'short_description': scenario.short_description, 'description': scenario.description,
             'image_key': '', 'image_path': '',
             'cabins': [str(cabin.pk)], 'services': [str(service.pk)]},
        )
        assert 'life-scenario' not in [s['slug'] for s in props(client, '/')['scenarios']]
        scenario.refresh_from_db()
        admin_client.post(
            reverse('admin:tish_stayscenario_change', args=[scenario.pk]),
            {'name': scenario.name, 'slug': scenario.slug, 'is_published': 'on', 'sort_order': '5',
             'short_description': scenario.short_description, 'description': scenario.description,
             'image_key': '', 'image_path': '',
             'cabins': [str(cabin.pk)], 'services': [str(service.pk)]},
        )
        assert 'life-scenario' in [s['slug'] for s in props(client, '/')['scenarios']]

        response = admin_client.post(
            reverse('admin:tish_stayscenario_delete', args=[scenario.pk]), {'post': 'yes'}
        )
        assert response.status_code == 302
        assert not StayScenario.objects.filter(pk=scenario.pk).exists()
        # Связанные домик и услуга не пострадали.
        assert Cabin.objects.filter(pk=cabin.pk).exists()
        assert Service.objects.filter(pk=service.pk).exists()


# ---------- Раздел 7: управление территориями ----------


@pytest.mark.django_db
class TestTerritoryLifecycle:
    def _form(self, **overrides) -> dict:
        data = {
            'name': 'Точка QA', 'slug': 'qa-point', 'point_type': 'cabin',
            'is_published': 'on', 'sort_order': '0', 'short_description': 'Описание точки',
            'x_percent': '50.00', 'y_percent': '50.00', 'asset_key': '',
        }
        data.update(overrides)
        return data

    def test_create_appear_edit_hide_delete(self, client, admin_client, cabin_type) -> None:
        cabin = Cabin.objects.create(
            name='Домик на карте', slug='map-cabin', cabin_type=cabin_type, max_guests=2
        )
        response = admin_client.post(
            reverse('admin:tish_territorypoint_add'), self._form(cabin=str(cabin.pk))
        )
        assert response.status_code == 302, response.content.decode()[:800]
        point = TerritoryPoint.objects.get(slug='qa-point')

        data = next(p for p in props(client, '/')['territory_points'] if p['slug'] == 'qa-point')
        assert data['name'] == 'Точка QA'
        assert data['cabin'] == {'slug': 'map-cabin', 'name': 'Домик на карте',
                                 'url': '/cabins/map-cabin/'}

        # Изменение координат.
        admin_client.post(
            reverse('admin:tish_territorypoint_change', args=[point.pk]),
            self._form(cabin=str(cabin.pk), x_percent='77.50', y_percent='12.25'),
        )
        data = next(p for p in props(client, '/')['territory_points'] if p['slug'] == 'qa-point')
        assert data['x_percent'] == 77.5 and data['y_percent'] == 12.25

        # Скрытие маркера.
        point.refresh_from_db()
        hide_form = self._form(cabin=str(cabin.pk), x_percent='77.50', y_percent='12.25')
        hide_form.pop('is_published')
        admin_client.post(
            reverse('admin:tish_territorypoint_change', args=[point.pk]), hide_form,
        )
        assert 'qa-point' not in [p['slug'] for p in props(client, '/')['territory_points']]

        # Удаление тестовой точки.
        response = admin_client.post(
            reverse('admin:tish_territorypoint_delete', args=[point.pk]), {'post': 'yes'}
        )
        assert response.status_code == 302
        assert not TerritoryPoint.objects.filter(pk=point.pk).exists()
        assert Cabin.objects.filter(pk=cabin.pk).exists()

    @pytest.mark.parametrize('x,y', [('150.00', '50.00'), ('-5.00', '50.00'), ('50.00', '100.01')])
    def test_coordinates_out_of_range_rejected(self, admin_client, cabin_type, x, y) -> None:
        cabin = Cabin.objects.create(
            name='Домик валидации', slug='valid-cabin', cabin_type=cabin_type, max_guests=2
        )
        response = admin_client.post(
            reverse('admin:tish_territorypoint_add'), self._form(cabin=str(cabin.pk), x_percent=x, y_percent=y)
        )
        assert response.status_code == 200
        assert not TerritoryPoint.objects.filter(slug='qa-point').exists()

    def test_type_link_validation(self, admin_client, cabin_type) -> None:
        cabin = Cabin.objects.create(
            name='Домик валидации', slug='valid-cabin', cabin_type=cabin_type, max_guests=2
        )
        service = Service.objects.create(name='Баня валидации', slug='valid-sauna')

        # Тип «Домик» без домика — отклонено.
        response = admin_client.post(reverse('admin:tish_territorypoint_add'), self._form())
        assert response.status_code == 200
        assert 'укажите связанный домик' in response.content.decode()

        # Тип «Домик» с услугой — отклонено.
        response = admin_client.post(
            reverse('admin:tish_territorypoint_add'),
            self._form(cabin=str(cabin.pk), service=str(service.pk)),
        )
        assert response.status_code == 200
        assert not TerritoryPoint.objects.filter(slug='qa-point').exists()

        # Тип «Баня» со связанной услугой — принято.
        response = admin_client.post(
            reverse('admin:tish_territorypoint_add'),
            self._form(slug='qa-sauna', point_type='sauna', cabin='', service=str(service.pk)),
        )
        assert response.status_code == 302

        # Тип «Другое» с домиком — отклонено.
        response = admin_client.post(
            reverse('admin:tish_territorypoint_add'),
            self._form(slug='qa-other', point_type='other', cabin=str(cabin.pk)),
        )
        assert response.status_code == 200
        assert not TerritoryPoint.objects.filter(slug='qa-other').exists()


# ---------- Раздел 8: управление галереей ----------


@pytest.mark.django_db
class TestGalleryManagement:
    def test_counts_layout_order_and_delete(self, client, admin_client) -> None:
        assert props(client, '/')['gallery_images'] == []
        assert props(client, '/')['visible_sections']['gallery'] is False

        created = []
        layouts = ['wide', 'portrait', 'standard']
        for index in range(1, 11):
            layout = layouts[(index - 1) % 3]
            response = admin_client.post(
                reverse('admin:tish_galleryimage_add'),
                {'title': f'Кадр {index}', 'layout_variant': layout, 'is_published': 'on',
                 'sort_order': str(index), 'caption': f'Подпись {index}',
                 'alt_text': f'Alt {index}', 'image_key': f'qa-frame-{index}',
                 'image_path': f'/static/images/gallery/qa-{index}.webp'},
            )
            assert response.status_code == 302, response.content.decode()[:500]
            created.append(GalleryImage.objects.get(image_key=f'qa-frame-{index}'))

        # 10 опубликованных кадров: порядок и пропорции соответствуют Admin.
        props_now = props(client, '/')['gallery_images']
        assert len(props_now) == 10
        assert [g['id'] for g in props_now] == [g.pk for g in created]
        assert props_now[0]['layout_variant'] == 'wide'
        assert props_now[0]['alt_text'] == 'Alt 1'

        # 5 кадров.
        GalleryImage.objects.filter(sort_order__gt=5).update(is_published=False)
        props_now = props(client, '/')['gallery_images']
        assert len(props_now) == 5
        assert [g['id'] for g in props_now] == [g.pk for g in created[:5]]

        # 1 кадр — широкий формат сохраняется.
        GalleryImage.objects.exclude(pk=created[0].pk).update(is_published=False)
        props_one = props(client, '/')['gallery_images']
        assert len(props_one) == 1 and props_one[0]['title'] == 'Кадр 1'
        assert props_one[0]['layout_variant'] == 'wide'

        # 0 кадров — секция исчезает.
        GalleryImage.objects.update(is_published=False)
        data = props(client, '/')
        assert data['gallery_images'] == []
        assert data['visible_sections']['gallery'] is False

        # Удаление тестовых записей.
        for frame in created:
            response = admin_client.post(
                reverse('admin:tish_galleryimage_delete', args=[frame.pk]), {'post': 'yes'}
            )
            assert response.status_code == 302
        assert GalleryImage.objects.count() == 0


# ---------- Раздел 9: управление FAQ ----------


@pytest.mark.django_db
class TestFaqManagement:
    def test_full_cycle(self, client, admin_client) -> None:
        response = admin_client.post(
            reverse('admin:tish_faqitem_add'),
            {'question': 'Вопрос QA?', 'answer': 'Ответ QA.', 'is_published': 'on', 'sort_order': '10'},
        )
        assert response.status_code == 302
        item = FAQItem.objects.get(question='Вопрос QA?')

        data = props(client, '/')
        entry = next(f for f in data['faq_items'] if f['id'] == item.pk)
        assert entry['answer'] == 'Ответ QA.'

        # Редактирование ответа и порядка.
        admin_client.post(
            reverse('admin:tish_faqitem_change', args=[item.pk]),
            {'question': 'Вопрос QA?', 'answer': 'Новый ответ QA.', 'is_published': 'on', 'sort_order': '1'},
        )
        entry = next(f for f in props(client, '/')['faq_items'] if f['id'] == item.pk)
        assert entry['answer'] == 'Новый ответ QA.'
        assert props(client, '/')['faq_items'][0]['id'] == item.pk

        # Скрытие всех вопросов убирает секцию.
        item.refresh_from_db()
        admin_client.post(
            reverse('admin:tish_faqitem_change', args=[item.pk]),
            {'question': 'Вопрос QA?', 'answer': 'Новый ответ QA.', 'sort_order': '1'},
        )
        data = props(client, '/')
        assert data['faq_items'] == []
        assert data['visible_sections']['faq'] is False

        # Повторная публикация.
        item.refresh_from_db()
        admin_client.post(
            reverse('admin:tish_faqitem_change', args=[item.pk]),
            {'question': 'Вопрос QA?', 'answer': 'Новый ответ QA.', 'is_published': 'on', 'sort_order': '1'},
        )
        assert len(props(client, '/')['faq_items']) == 1

        response = admin_client.post(
            reverse('admin:tish_faqitem_delete', args=[item.pk]), {'post': 'yes'}
        )
        assert response.status_code == 302
        assert FAQItem.objects.count() == 0


# ---------- Раздел 10: секции сайта через SiteSettings ----------


@pytest.mark.django_db
class TestSectionToggles:
    FLAGS = ['about', 'scenarios', 'services', 'territory', 'gallery', 'faq']

    def _settings_form(self, site: SiteSettings, enabled: list[str]) -> dict:
        data = {
            'key': SiteSettings.KEY, 'name': site.name, 'slogan': site.slogan,
            'description': site.description, 'phone': site.phone, 'email': site.email,
            'address': site.address, 'telegram': site.telegram, 'whatsapp': site.whatsapp,
            'meta_title': site.meta_title, 'meta_description': site.meta_description,
        }
        for flag in self.FLAGS:
            if flag in enabled:
                data[f'enable_{flag}'] = 'on'
        return data

    @pytest.mark.parametrize('section', FLAGS)
    def test_toggle_off_via_admin_keeps_other_sections(self, client, admin_client, demo, section) -> None:
        site = SiteSettings.objects.get()
        before = props(client, '/')
        assert all(before['visible_sections'].values())

        enabled = [flag for flag in self.FLAGS if flag != section]
        response = admin_client.post(
            reverse('admin:tish_sitesettings_change', args=[site.pk]),
            self._settings_form(site, enabled),
        )
        assert response.status_code == 302

        after = props(client, '/')
        assert after['visible_sections'][section] is False
        assert all(after['visible_sections'][flag] for flag in enabled)
        assert after['site_settings'][f'enable_{section}'] is False
        # Остальные коллекции сохранились (выключенная секция опусташается штатно).
        own_collection = {
            'scenarios': 'scenarios', 'services': 'services',
            'territory': 'territory_points', 'gallery': 'gallery_images', 'faq': 'faq_items',
        }.get(section)
        for collection in ('scenarios', 'services', 'territory_points', 'gallery_images', 'faq_items'):
            if collection != own_collection:
                assert len(after[collection]) == len(before[collection])

    def test_toggle_all_back_on(self, client, admin_client, demo) -> None:
        site = SiteSettings.objects.get()
        admin_client.post(
            reverse('admin:tish_sitesettings_change', args=[site.pk]),
            self._settings_form(site, []),
        )
        assert not any(props(client, '/')['visible_sections'].values())
        admin_client.post(
            reverse('admin:tish_sitesettings_change', args=[site.pk]),
            self._settings_form(site, self.FLAGS),
        )
        assert all(props(client, '/')['visible_sections'].values())

    def test_singleton_cannot_be_added_or_deleted(self, admin_client, demo) -> None:
        assert admin_client.get(reverse('admin:tish_sitesettings_add')).status_code == 403
        site = SiteSettings.objects.get()
        assert admin_client.get(
            reverse('admin:tish_sitesettings_delete', args=[site.pk])
        ).status_code == 403


# ---------- Раздел 11: PageContent ----------


@pytest.mark.django_db
class TestPageContentEditing:
    PAGE_BY_KEY = {
        'hero': '/', 'wheel': '/', 'about': '/', 'scenarios': '/', 'services': '/',
        'territory': '/', 'gallery_heading': '/', 'faq_heading': '/', 'booking': '/',
        'catalog': '/cabins/', 'cabin_detail': '/cabins/a-frame/', 'footer': '/',
        'not_found': '/cabins/unknown/',
    }

    def _form(self, block: PageContent, **overrides) -> dict:
        data = {
            'key': block.key, 'is_published': 'on',
            'sort_order': str(block.sort_order), 'eyebrow': block.eyebrow,
            'title': block.title, 'title_continuation': block.title_continuation,
            'subtitle': block.subtitle, 'body': block.body, 'cta_label': block.cta_label,
            'cta_url': block.cta_url, 'secondary_cta_label': block.secondary_cta_label,
            'secondary_cta_url': block.secondary_cta_url,
            'items': json.dumps(block.items or [], ensure_ascii=False),
        }
        data.update(overrides)
        # None в overrides означает «убрать чекбокс из POST».
        return {key: value for key, value in data.items() if value is not None}

    @pytest.mark.parametrize('key', list(PAGE_BY_KEY))
    def test_edit_title_and_text_reaches_public_page(self, client, admin_client, demo, key) -> None:
        block = PageContent.objects.get(key=key)
        response = admin_client.post(
            reverse('admin:tish_pagecontent_change', args=[block.pk]),
            self._form(block, eyebrow='QA Надзаголовок', title=f'QA Заголовок {key}',
                       body=f'QA Основной текст {key}\nВторая строка.'),
        )
        assert response.status_code == 302, response.content.decode()[:800]

        page = props(client, self.PAGE_BY_KEY[key])
        edited = page['page_content'][key]
        assert edited['title'] == f'QA Заголовок {key}'
        assert edited['eyebrow'] == 'QA Надзаголовок'
        assert edited['body'] == f'QA Основной текст {key}\nВторая строка.'

    def test_long_and_multiline_values(self, client, admin_client, demo) -> None:
        block = PageContent.objects.get(key='hero')
        long_title = ('Очень длинный заголовок ' * 8).strip()  # 183 символа
        long_subtitle = ('Подзаголовок ' * 38).strip()  # 493 символа
        multiline = 'Первая строка\n\nВторая строка\nТретья строка'
        response = admin_client.post(
            reverse('admin:tish_pagecontent_change', args=[block.pk]),
            self._form(block, title=long_title, subtitle=long_subtitle, body=multiline),
        )
        assert response.status_code == 302
        hero = props(client, '/')['page_content']['hero']
        assert hero['title'] == long_title
        assert hero['subtitle'] == long_subtitle
        assert hero['body'] == multiline

    def test_unpublished_block_falls_back(self, client, admin_client, demo) -> None:
        block = PageContent.objects.get(key='hero')
        admin_client.post(
            reverse('admin:tish_pagecontent_change', args=[block.pk]),
            self._form(block, title='Черновой заголовок', is_published=None),
        )
        page = props(client, '/')
        assert 'hero' not in page['page_content']
        assert page['page_meta']['title']  # страница отдаётся штатно с fallback-метаданными

    def test_invalid_items_rejected(self, admin_client, demo) -> None:
        block = PageContent.objects.get(key='about')
        response = admin_client.post(
            reverse('admin:tish_pagecontent_change', args=[block.pk]),
            self._form(block, items='[{"wrong": true}]'),
        )
        assert response.status_code == 200
        assert 'Структурированные элементы' in response.content.decode()
        block.refresh_from_db()
        assert block.items != [{'wrong': True}]

    def test_unknown_key_cannot_be_created_even_via_post(self, admin_client) -> None:
        response = admin_client.post(
            reverse('admin:tish_pagecontent_add'),
            {'key': 'hacked', 'is_published': 'on', 'sort_order': '0', 'title': 'X',
             'eyebrow': '', 'title_continuation': '', 'subtitle': '', 'body': '',
             'cta_label': '', 'cta_url': '', 'secondary_cta_label': '',
             'secondary_cta_url': '', 'items': '[]'},
        )
        assert response.status_code == 200
        assert not PageContent.objects.filter(key='hacked').exists()


# ---------- Раздел 12: бренд и контакты ----------


@pytest.mark.django_db
class TestBrandAndContacts:
    def test_full_rebrand_via_admin(self, client, admin_client, demo, media_root) -> None:
        site = SiteSettings.objects.get()
        response = admin_client.post(
            reverse('admin:tish_sitesettings_change', args=[site.pk]),
            {
                'key': SiteSettings.KEY, 'name': 'Глэмпинг QA Лес', 'slogan': 'Слоган QA',
                'description': 'Описание бренда QA', 'phone': '+7 900 555-44-33',
                'email': 'qa@example.com', 'address': 'Ленинградская обл., дер. QA',
                'telegram': 'https://t.me/qa_glamp', 'whatsapp': 'https://wa.me/79005554433',
                'meta_title': 'SEO заголовок QA', 'meta_description': 'SEO описание QA',
                'enable_about': 'on', 'enable_scenarios': 'on', 'enable_services': 'on',
                'enable_territory': 'on', 'enable_gallery': 'on', 'enable_faq': 'on',
                'logo': png_upload('brand-logo.png'), 'favicon': png_upload('fav.png', size=(16, 16)),
            },
        )
        assert response.status_code == 302, response.content.decode()[:800]

        page = props(client, '/')
        settings = page['site_settings']
        assert settings['name'] == 'Глэмпинг QA Лес'
        assert settings['slogan'] == 'Слоган QA'
        assert settings['phone'] == '+7 900 555-44-33'
        assert settings['email'] == 'qa@example.com'
        assert settings['address'] == 'Ленинградская обл., дер. QA'
        assert settings['telegram_url'] == 'https://t.me/qa_glamp'
        assert settings['whatsapp_url'] == 'https://wa.me/79005554433'
        assert settings['logo_url'].startswith('/media/brand/')
        assert page['page_meta']['title'] == 'SEO заголовок QA'
        assert page['page_meta']['description'] == 'SEO описание QA'

        # Метаданные присутствуют в исходном HTML всех публичных страниц.
        for url in ('/', '/cabins/', '/cabins/a-frame/', '/cabins/unknown/'):
            html = client.get(url).content.decode()
            assert 'SEO заголовок QA' in html
            assert settings['favicon_url'] in html

    def test_unsafe_and_partial_contacts_sanitized(self, client, admin_client, demo) -> None:
        site = SiteSettings.objects.get()
        admin_client.post(
            reverse('admin:tish_sitesettings_change', args=[site.pk]),
            {
                'key': SiteSettings.KEY, 'name': site.name, 'telegram': 'javascript:alert(1)',
                'whatsapp': '@qa', 'phone': '', 'email': '', 'address': '', 'slogan': '',
                'description': '', 'meta_title': '', 'meta_description': '',
                'enable_about': 'on', 'enable_scenarios': 'on', 'enable_services': 'on',
                'enable_territory': 'on', 'enable_gallery': 'on', 'enable_faq': 'on',
            },
        )
        settings = props(client, '/')['site_settings']
        assert settings['telegram_url'] == ''
        assert settings['whatsapp_url'] == ''
        assert settings['logo_url'] == ''  # пустой логотип — текстовый fallback на фронте


# ---------- Раздел 13: заявки ----------


@pytest.mark.django_db
class TestBookingOwnerWorkflow:
    def test_public_form_to_admin_status_and_search(self, client, admin_client, demo) -> None:
        response = client.post('/booking/request/', {
            'name': 'Заявка QA', 'phone': '+79007776655', 'cabin': 'a-frame',
            'guests': '2', 'check_in': '2030-01-10', 'check_out': '2030-01-12',
            'comment': 'Нужен поздний заезд.', 'consent': '1',
        })
        assert response.status_code == 303
        booking = BookingRequest.objects.get(name='Заявка QA')
        assert booking.status == BookingRequest.Status.NEW
        assert booking.cabin.slug == 'a-frame'

        # Появление в Admin: список и карточка со всеми данными.
        changelist = admin_client.get(reverse('admin:tish_bookingrequest_changelist'))
        html = changelist.content.decode()
        assert 'Заявка QA' in html and '+79007776655' in html and 'А-фрейм' in html

        change = admin_client.get(
            reverse('admin:tish_bookingrequest_change', args=[booking.pk])
        )
        content = change.content.decode()
        for snippet in ('Заявка QA', '+79007776655', 'Нужен поздний заезд.', '10 января 2030'):
            assert snippet in content

        # Смена статуса.
        response = admin_client.post(
            reverse('admin:tish_bookingrequest_change', args=[booking.pk]),
            {'status': BookingRequest.Status.CONTACTED},
        )
        assert response.status_code == 302
        booking.refresh_from_db()
        assert booking.status == BookingRequest.Status.CONTACTED

        # Фильтры и поиск.
        assert admin_client.get(
            reverse('admin:tish_bookingrequest_changelist'),
            {'status__exact': BookingRequest.Status.CONTACTED},
        ).status_code == 200
        filtered = admin_client.get(
            reverse('admin:tish_bookingrequest_changelist'),
            {'status__exact': BookingRequest.Status.NEW},
        ).content.decode()
        assert 'Заявка QA' not in filtered
        assert 'Заявка QA' in admin_client.get(
            reverse('admin:tish_bookingrequest_changelist'), {'q': 'Заявка QA'}
        ).content.decode()

        # Персональные данные не попадают в публичные пропсы.
        for url in ('/', '/cabins/', '/cabins/a-frame/'):
            assert '+79007776655' not in json.dumps(props(client, url), ensure_ascii=False)

    def test_add_booking_via_admin_forbidden(self, admin_client, demo) -> None:
        assert admin_client.get(
            reverse('admin:tish_bookingrequest_add')
        ).status_code == 403


# ---------- Раздел 14: права доступа ----------


def _staff_client(client, django_user_model, *, username: str, permissions: list[Permission]) -> Client:
    user = django_user_model.objects.create_user(username=username, password='x' * 12, is_staff=True)
    user.user_permissions.set(permissions)
    client.force_login(user)
    return client


def _tish_permissions(*codenames: str) -> list[Permission]:
    return list(Permission.objects.filter(
        content_type__app_label='tish', codename__in=codenames
    ))


CONTENT_CODENAMES = [f'{action}_{model}' for model in (
    'cabin', 'cabintype', 'amenity', 'cabinimage', 'service', 'stayscenario',
    'territorypoint', 'galleryimage', 'faqitem', 'pagecontent', 'sitesettings',
) for action in ('view', 'add', 'change', 'delete')]


@pytest.mark.django_db
class TestRolePermissions:
    def test_content_manager_group(self, client, django_user_model, admin_client, cabin_type) -> None:
        group = Group.objects.create(name='Контент-менеджеры')
        group.permissions.set(_tish_permissions(*CONTENT_CODENAMES))
        user = django_user_model.objects.create_user(
            username='content-qa', password='x' * 12, is_staff=True
        )
        user.groups.add(group)
        client.force_login(user)

        # Контент доступен.
        assert client.get(reverse('admin:tish_cabin_changelist')).status_code == 200
        response = client.post(
            reverse('admin:tish_cabin_add'),
            {'images-TOTAL_FORMS': '0', 'images-INITIAL_FORMS': '0',
             'images-MIN_NUM_FORMS': '0', 'images-MAX_NUM_FORMS': '0',
             'name': 'Домик менеджера', 'slug': 'manager-cabin',
             'cabin_type': str(cabin_type.pk), 'max_guests': '2', 'sort_order': '0',
             'is_published': 'on'},
        )
        assert response.status_code == 302
        assert Cabin.objects.filter(slug='manager-cabin').exists()

        # Пользователи и заявки закрыты, в том числе по прямым URL.
        assert client.get(reverse('admin:auth_user_changelist')).status_code == 403
        assert client.get(reverse('admin:tish_bookingrequest_changelist')).status_code == 403
        booking = BookingRequest.objects.create(
            name='Гость', phone='+79000000000', guests=1, consent=True
        )
        assert client.get(
            reverse('admin:tish_bookingrequest_change', args=[booking.pk])
        ).status_code == 403

    def test_bookings_operator_group(self, client, django_user_model, demo) -> None:
        group = Group.objects.create(name='Операторы заявок')
        group.permissions.set(_tish_permissions('view_bookingrequest', 'change_bookingrequest'))
        user = django_user_model.objects.create_user(
            username='operator-qa', password='x' * 12, is_staff=True
        )
        user.groups.add(group)
        client.force_login(user)

        booking = BookingRequest.objects.create(
            name='Гость оператора', phone='+79001110011', guests=1, consent=True
        )
        # Работает только с заявками.
        assert client.get(reverse('admin:tish_bookingrequest_changelist')).status_code == 200
        assert 'Гость оператора' in client.get(
            reverse('admin:tish_bookingrequest_changelist')
        ).content.decode()
        response = client.post(
            reverse('admin:tish_bookingrequest_change', args=[booking.pk]),
            {'status': BookingRequest.Status.CLOSED},
        )
        assert response.status_code == 302
        booking.refresh_from_db()
        assert booking.status == BookingRequest.Status.CLOSED

        # Сайт менять не может, удаление заявок закрыто.
        assert client.get(reverse('admin:tish_cabin_changelist')).status_code == 403
        assert client.get(reverse('admin:tish_service_add')).status_code == 403
        assert client.get(
            reverse('admin:tish_bookingrequest_delete', args=[booking.pk])
        ).status_code == 403

    def test_upload_follows_model_permission(self, client, django_user_model, cabin_type) -> None:
        # Менеджер с полным доступом к домикам, но без права добавления изображений.
        codenames = [c for c in CONTENT_CODENAMES if not c.startswith(('add_cabinimage', 'view_cabinimage'))]
        user = django_user_model.objects.create_user(
            username='limited-qa', password='x' * 12, is_staff=True
        )
        user.user_permissions.set(_tish_permissions(*codenames))
        client.force_login(user)
        cabin = Cabin.objects.create(
            name='Домик лимита', slug='limit-cabin', cabin_type=cabin_type, max_guests=2
        )
        response = client.post(
            reverse('admin:tish_cabinimage_add'),
            {'cabin': str(cabin.pk), 'asset_key': 'limit-key', 'category': 'exterior',
             'sort_order': '0', 'alt': '', 'file_path': '', 'image': png_upload()},
        )
        assert response.status_code == 403
        assert not CabinImage.objects.filter(asset_key='limit-key').exists()

    def test_non_staff_user_redirected_to_login(self, client, django_user_model) -> None:
        user = django_user_model.objects.create_user(username='guest-qa', password='x' * 12)
        client.force_login(user)
        response = client.get(reverse('admin:tish_cabin_changelist'))
        assert response.status_code == 302
        assert reverse('admin:login') in response.url
