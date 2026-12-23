"""CMS 2: PageContent, SiteSettings, загрузка изображений, безопасное удаление.

Медиа-файлы пишутся во временный MEDIA_ROOT (фикстура media_root),
реальные заявки и вручную загруженные файлы не затрагиваются.

Data-миграция 0006 засеивает PageContent и в тестовой БД — в тестах,
где нужен «чистый лист», таблица блоков очищается фикстурой.
"""

import io

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import RequestFactory
from django.utils.functional import empty
from PIL import Image

from tish.models import (
    BookingRequest,
    Cabin,
    CabinImage,
    CabinType,
    GalleryImage,
    PageContent,
    Service,
    SiteSettings,
    StayScenario,
    TerritoryPoint,
)
from tish.serializers import (
    serialize_gallery_image,
    serialize_image,
    serialize_service,
    serialize_territory_point,
)

# Data-миграция 0006 засеивает PageContent и в тестовой БД; тестам нужен чистый лист.
pytestmark = pytest.mark.usefixtures('wipe_page_content')


def make_png(width: int = 8, height: int = 8, color: tuple[int, int, int] = (20, 60, 40)) -> bytes:
    buffer = io.BytesIO()
    Image.new('RGB', (width, height), color).save(buffer, format='PNG')
    return buffer.getvalue()


@pytest.fixture()
def media_root(tmp_path, settings):
    """Временный MEDIA_ROOT и сброс кэшированного default_storage."""
    settings.MEDIA_ROOT = tmp_path / 'media'
    from django.core.files.storage import default_storage

    default_storage._wrapped = empty
    return settings.MEDIA_ROOT


@pytest.fixture()
def wipe_page_content(db):
    PageContent.objects.all().delete()


@pytest.fixture()
def superuser_request(db, django_user_model):
    user = django_user_model.objects.create_superuser(username='root', password='pw')
    request = RequestFactory().get('/')
    request.user = user
    return request


@pytest.fixture()
def cabin(db):
    cabin_type = CabinType.objects.create(name='А-фрейм', slug='a-frame')
    return Cabin.objects.create(
        name='А-фрейм', slug='a-frame', cabin_type=cabin_type, max_guests=2
    )


@pytest.fixture()
def cabin_image(cabin):
    return CabinImage.objects.create(
        cabin=cabin,
        asset_key='cabin-a-frame-cover',
        file_path='/static/images/cabins/cabin-a-frame-cover.png',
        alt='Экстерьер домика «А-фрейм»',
        is_cover=True,
    )


@pytest.fixture()
def uploaded_png() -> SimpleUploadedFile:
    return SimpleUploadedFile('photo.png', make_png(), content_type='image/png')


# ---------- PageContent ----------


class TestPageContent:
    def test_create_and_edit(self, db):
        block = PageContent.objects.create(key='hero', title='ТИШЬ', sort_order=0)
        block.title = 'Новый заголовок'
        block.full_clean()
        block.save()
        block.refresh_from_db()
        assert block.title == 'Новый заголовок'

    def test_key_unique(self, db):
        PageContent.objects.create(key='hero')
        with pytest.raises(Exception):
            PageContent.objects.create(key='hero')

    def test_unknown_key_rejected(self, db):
        block = PageContent(key='made_up_key', title='x')
        with pytest.raises(ValidationError):
            block.full_clean()

    def test_all_spec_keys_allowed(self, db):
        for key in PageContent.KEYS:
            PageContent(key=key).full_clean()

    @pytest.mark.parametrize(
        'items',
        [
            {'not': 'a list'},
            ['plain string'],
            [{}],
            [{'text': 'без заголовка'}],
            [{'title': ''}],
            [{'title': 'x', 'text': 42}],
            [{'title': 'y' * 201}],
            [{'title': 'ok', 'text': 'z' * 1001}],
        ],
    )
    def test_items_invalid_schema_rejected(self, db, items):
        block = PageContent(key='about', items=items)
        with pytest.raises(ValidationError):
            block.full_clean()

    def test_items_too_many_rejected(self, db):
        block = PageContent(
            key='about', items=[{'title': f'тезис {i}'} for i in range(21)]
        )
        with pytest.raises(ValidationError):
            block.full_clean()

    def test_items_valid_accepted(self, db):
        block = PageContent(
            key='about',
            items=[{'title': 'Архитектурные дома', 'text': ''}, {'title': 'Лес и озеро'}],
        )
        block.full_clean()
        block.save()
        assert block.items[0]['title'] == 'Архитектурные дома'

    def test_is_published_and_sort_order_defaults(self, db):
        block = PageContent.objects.create(key='faq_heading')
        assert block.is_published is True
        assert block.sort_order == 0


# ---------- SiteSettings ----------


class TestSiteSettings:
    def test_new_flags_default_true(self, db):
        settings_obj = SiteSettings.get_solo()
        assert settings_obj.enable_about is True
        assert settings_obj.enable_territory is True

    def test_existing_flags_kept(self, db):
        settings_obj = SiteSettings.get_solo()
        assert settings_obj.enable_services is True
        assert settings_obj.enable_scenarios is True
        assert settings_obj.enable_gallery is True
        assert settings_obj.enable_faq is True

    def test_logo_and_favicon_fields_exist(self, db):
        settings_obj = SiteSettings.get_solo()
        assert settings_obj.logo.name == ''
        assert settings_obj.favicon.name == ''

    def test_singleton(self, db):
        first = SiteSettings.get_solo()
        second = SiteSettings.get_solo()
        assert first.pk == second.pk


# ---------- Загрузка изображений ----------


class TestImageUpload:
    def test_valid_png_uploaded(self, db, media_root, cabin, uploaded_png):
        image = CabinImage.objects.create(
            cabin=cabin, asset_key='cabin-a-frame-cover', image=uploaded_png
        )
        image.full_clean()
        assert image.image.name.startswith('cabins/')
        assert image.image.name.endswith('.png')

    def test_corrupted_image_rejected(self, db, media_root, cabin):
        image = CabinImage(
            cabin=cabin,
            asset_key='cabin-a-frame-cover',
            image=SimpleUploadedFile('photo.png', b'this is not an image'),
        )
        with pytest.raises(ValidationError):
            image.full_clean()

    def test_svg_rejected(self, db, media_root, cabin):
        svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
        image = CabinImage(
            cabin=cabin,
            asset_key='cabin-a-frame-cover',
            image=SimpleUploadedFile('icon.svg', svg, content_type='image/svg+xml'),
        )
        with pytest.raises(ValidationError):
            image.full_clean()

    def test_gif_rejected(self, db, media_root, cabin):
        buffer = io.BytesIO()
        Image.new('RGB', (4, 4)).save(buffer, format='GIF')
        image = CabinImage(
            cabin=cabin,
            asset_key='cabin-a-frame-cover',
            image=SimpleUploadedFile('anim.gif', buffer.getvalue()),
        )
        with pytest.raises(ValidationError):
            image.full_clean()

    def test_size_limit_enforced(self, db, media_root, settings, cabin):
        settings.TISH_IMAGE_MAX_UPLOAD_BYTES = 50
        image = CabinImage(
            cabin=cabin,
            asset_key='cabin-a-frame-cover',
            image=SimpleUploadedFile('big.png', make_png() + b'x' * 200),
        )
        with pytest.raises(ValidationError):
            image.full_clean()

    def test_user_filename_not_used(self, db, media_root, cabin):
        hostile = SimpleUploadedFile('../../etc/passwd.png', make_png())
        image = CabinImage.objects.create(
            cabin=cabin, asset_key='cabin-a-frame-cover', image=hostile
        )
        assert '..' not in image.image.name
        assert image.image.name.startswith('cabins/')
        assert image.image.name.rsplit('/', 1)[1].split('.')[0].isalnum()

    def test_upload_does_not_clear_file_path(self, db, media_root, cabin_image, uploaded_png):
        cabin_image.image = uploaded_png
        cabin_image.save()
        cabin_image.refresh_from_db()
        assert cabin_image.file_path == '/static/images/cabins/cabin-a-frame-cover.png'

    def test_uploaded_has_priority_in_serializer(self, db, media_root, cabin_image, uploaded_png):
        cabin_image.image = uploaded_png
        cabin_image.save()
        data = serialize_image(cabin_image)
        assert data.file_path.startswith('/media/cabins/')
        assert data.asset_key == 'cabin-a-frame-cover'

    def test_fallback_to_file_path(self, db, cabin_image):
        data = serialize_image(cabin_image)
        assert data.file_path == '/static/images/cabins/cabin-a-frame-cover.png'

    def test_service_upload_priority_and_fallback(self, db, media_root, uploaded_png):
        service = Service.objects.create(
            name='Баня', slug='banya', image_path='/static/images/services/service-banya.png'
        )
        assert serialize_service(service).image_path == '/static/images/services/service-banya.png'
        service.image = uploaded_png
        service.save()
        assert serialize_service(service).image_path.startswith('/media/services/')

    def test_gallery_upload_priority(self, db, media_root, uploaded_png):
        gallery = GalleryImage.objects.create(
            title='Кадр', image_key='gallery-architecture', image_path='/static/x.png'
        )
        gallery.image = uploaded_png
        gallery.save()
        assert serialize_gallery_image(gallery).image_path.startswith('/media/gallery/')

    def test_scenario_upload_priority(self, db, media_root, uploaded_png):
        scenario = StayScenario.objects.create(
            name='Сценарий', slug='s1', image_path='/static/y.png'
        )
        scenario.image = uploaded_png
        scenario.save()
        from tish.serializers import serialize_scenario

        assert serialize_scenario(scenario).image_path.startswith('/media/scenarios/')

    def test_territory_upload_top_priority(self, db, media_root, cabin, uploaded_png):
        point = TerritoryPoint.objects.create(
            slug='pier',
            name='Причал',
            point_type='pier',
            x_percent='82.00',
            y_percent='86.00',
            asset_key='territory-pier',
        )
        data = serialize_territory_point(point)
        assert data.image_path == '/static/images/territory/territory-pier.webp'
        point.image = uploaded_png
        point.save()
        data = serialize_territory_point(point)
        assert data.image_path.startswith('/media/territory/')


# ---------- Безопасное удаление домиков ----------


def make_booking(cabin=None):
    return BookingRequest.objects.create(
        name='Иван',
        phone='+7 900 000-00-00',
        cabin=cabin,
        guests=2,
        consent=True,
    )


class TestCabinDeletion:
    def test_delete_view_blocked_with_message(self, db, admin_client, cabin):
        make_booking(cabin)
        response = admin_client.post(f'/admin/tish/cabin/{cabin.pk}/delete/')
        assert response.status_code == 302
        assert response.url == f'/admin/tish/cabin/{cabin.pk}/change/'
        assert Cabin.objects.filter(pk=cabin.pk).exists()

    def test_delete_view_allowed_without_bookings(self, db, admin_client, cabin):
        response = admin_client.post(f'/admin/tish/cabin/{cabin.pk}/delete/', {'post': 'yes'})
        assert not Cabin.objects.filter(pk=cabin.pk).exists()

    def test_bulk_delete_skips_cabins_with_bookings(self, db, admin_client, cabin):
        other_type = CabinType.objects.create(name='Барнхаус', slug='barnhouse')
        free_cabin = Cabin.objects.create(
            name='Барнхаус', slug='barnhouse', cabin_type=other_type, max_guests=4
        )
        make_booking(cabin)
        response = admin_client.post(
            '/admin/tish/cabin/',
            {'action': 'delete_selected', '_selected_action': [cabin.pk, free_cabin.pk], 'post': 'yes'},
        )
        assert response.status_code == 302
        assert Cabin.objects.filter(pk=cabin.pk).exists()
        assert not Cabin.objects.filter(pk=free_cabin.pk).exists()


# ---------- Безопасность заявок ----------


class TestBookingRequestDeletion:
    def _staff_client(self, client, django_user_model, *, superuser: bool):
        user = django_user_model.objects.create_user(
            username='manager' if not superuser else 'root',
            password='password',
            is_staff=True,
            is_superuser=superuser,
        )
        if not superuser:
            from django.contrib.auth.models import Permission

            for codename in (
                'view_bookingrequest',
                'change_bookingrequest',
                'delete_bookingrequest',
            ):
                user.user_permissions.add(
                    Permission.objects.get(
                        content_type__app_label='tish', codename=codename
                    )
                )
        client.force_login(user)
        return client

    def test_staff_cannot_delete(self, db, client, django_user_model):
        self._staff_client(client, django_user_model, superuser=False)
        booking = make_booking()
        response = client.post(
            '/admin/tish/bookingrequest/',
            {'action': 'delete_selected', '_selected_action': [booking.pk], 'post': 'yes'},
        )
        # Действие удаления недоступно обычному редактору (403 или changelist без действия).
        assert response.status_code in (200, 403)
        assert BookingRequest.objects.filter(pk=booking.pk).exists()

    def test_superuser_can_delete(self, db, client, django_user_model):
        self._staff_client(client, django_user_model, superuser=True)
        booking = make_booking()
        response = client.post(
            '/admin/tish/bookingrequest/',
            {'action': 'delete_selected', '_selected_action': [booking.pk], 'post': 'yes'},
        )
        assert response.status_code == 302
        assert not BookingRequest.objects.filter(pk=booking.pk).exists()

    def test_delete_queryset_guard(self, db, django_user_model):
        booking = make_booking()
        from django.contrib.admin.sites import AdminSite

        from tish.admin import BookingRequestAdmin

        modeladmin = BookingRequestAdmin(BookingRequest, AdminSite())
        staff_user = django_user_model(
            username='m', is_staff=True, is_superuser=False, is_active=True
        )
        request = type('R', (), {'user': staff_user})()
        with pytest.raises(PermissionDenied):
            modeladmin.delete_queryset(request, BookingRequest.objects.all())
        assert BookingRequest.objects.filter(pk=booking.pk).exists()


# ---------- Идемпотентность начального наполнения ----------


class TestPageContentSeed:
    def test_seed_creates_13_blocks_without_duplicates(self, db):
        call_command('seed_demo')
        call_command('seed_demo')
        assert PageContent.objects.count() == len(PageContent.KEYS)
        assert set(PageContent.objects.values_list('key', flat=True)) == set(PageContent.KEYS)

    def test_owner_edits_not_overwritten_by_seed(self, db):
        call_command('seed_demo')
        block = PageContent.objects.get(key='hero')
        block.title = 'Свой заголовок владельца'
        block.save()
        call_command('seed_demo')
        block.refresh_from_db()
        assert block.title == 'Свой заголовок владельца'


# ---------- Admin smoke ----------


class TestCmsAdmin:
    def test_page_content_admin_pages(self, db, admin_client):
        block = PageContent.objects.create(key='hero', title='ТИШЬ')
        assert admin_client.get('/admin/tish/pagecontent/').status_code == 200
        assert admin_client.get('/admin/tish/pagecontent/add/').status_code == 200
        assert admin_client.get(f'/admin/tish/pagecontent/{block.pk}/change/').status_code == 200

    def test_page_content_admin_search(self, db, admin_client):
        PageContent.objects.create(key='hero', title='ТИШЬ')
        response = admin_client.get('/admin/tish/pagecontent/?q=hero')
        assert response.status_code == 200

    def test_key_widget_is_select_with_fixed_keys(self, db, admin_client):
        response = admin_client.get('/admin/tish/pagecontent/add/')
        for key in PageContent.KEYS:
            assert f'value="{key}"' in response.content.decode()

    def test_settings_admin_page(self, db, admin_client):
        SiteSettings.get_solo()
        response = admin_client.get('/admin/tish/sitesettings/1/change/')
        assert response.status_code == 200
        content = response.content.decode()
        assert 'Логотип' in content
        assert 'Favicon' in content
