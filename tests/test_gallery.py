from io import StringIO

import pytest
from django.core.management import call_command
from django.urls import reverse

from tish.models import GalleryImage, SiteSettings

pytestmark = pytest.mark.django_db


def get_index(client):
    response = client.get('/', HTTP_X_INERTIA='true')
    assert response.status_code == 200
    return response.json()


def test_gallery_inertia_contract(client):
    later = GalleryImage.objects.create(title='Вечер', image_key='evening', sort_order=20)
    first = GalleryImage.objects.create(
        title='Утро',
        caption='Туман у воды',
        image_key='lake',
        image_path='media/assets/gallery/lake.webp',
        alt_text='Лесное озеро',
        layout_variant=GalleryImage.Layout.WIDE,
        sort_order=10,
    )
    tie = GalleryImage.objects.create(title='Лес', image_key='forest', sort_order=10)
    GalleryImage.objects.create(title='Черновик', image_key='draft', is_published=False)

    page = get_index(client)
    assert page['component'] == 'Index'
    props = page['props']
    assert props['name'] == 'Tish'
    assert all(props[key] == [] for key in ('cabins', 'scenarios', 'services', 'territory_points'))
    gallery = props['gallery_images']
    assert [image['id'] for image in gallery] == [first.pk, tie.pk, later.pk]
    assert gallery[0] == {
        'id': first.pk,
        'title': 'Утро',
        'caption': 'Туман у воды',
        'image_key': 'lake',
        'image_path': 'media/assets/gallery/lake.webp',
        'alt_text': 'Лесное озеро',
        'layout_variant': 'wide',
    }
    assert gallery[1]['image_path'] == ''


def test_gallery_is_empty_without_published_images(client):
    assert get_index(client)['props']['gallery_images'] == []


def test_gallery_can_be_disabled(client):
    SiteSettings.objects.create(name='ТИШЬ', enable_gallery=False)
    GalleryImage.objects.create(title='Утро', image_key='lake')
    assert get_index(client)['props']['gallery_images'] == []


def test_seed_gallery_is_idempotent_and_preserves_edits(client):
    call_command('seed_demo', stdout=StringIO())
    images = list(GalleryImage.objects.all())
    assert [image.image_key for image in images] == [
        'gallery-architecture', 'gallery-interior', 'gallery-forest', 'gallery-lake', 'gallery-evening',
    ]
    assert [image.layout_variant for image in images] == ['wide', 'portrait', 'portrait', 'wide', 'standard']
    assert [image.image_path for image in images] == [
        '/static/images/about/about-architecture-main.png',
        '/static/images/gallery/gallery-interior-panorama.png',
        '/static/images/hero/hero-scene-02-forest.webp',
        '/static/images/hero/hero-scene-03-lake.webp',
        '/static/images/gallery/gallery-evening-aframe.png',
    ]

    edited = images[0]
    edited.title = 'Другой заголовок'
    edited.image_path = '/media/gallery/new.webp'
    edited.sort_order = 99
    edited.is_published = False
    edited.save()
    call_command('seed_demo', stdout=StringIO())

    assert set(GalleryImage.objects.values_list('id', flat=True)) == {image.pk for image in images}
    edited.refresh_from_db()
    assert (edited.title, edited.image_path, edited.sort_order, edited.is_published) == (
        'Другой заголовок', '/media/gallery/new.webp', 99, False,
    )
    assert len(get_index(client)['props']['gallery_images']) == 4


def test_seed_gallery_only_preserves_site_settings():
    SiteSettings.objects.create(name='Свой бренд', enable_gallery=False)
    call_command('seed_demo', '--gallery-only', stdout=StringIO())
    assert GalleryImage.objects.count() == 5
    site = SiteSettings.objects.get()
    assert site.name == 'Свой бренд'
    assert not site.enable_gallery


def test_gallery_admin_crud(admin_client):
    response = admin_client.post(reverse('admin:tish_galleryimage_add'), {
        'title': 'Озеро', 'image_key': 'lake', 'layout_variant': 'wide', 'sort_order': 20,
    })
    assert response.status_code == 302
    image = GalleryImage.objects.get(image_key='lake')
    assert not image.is_published
    changelist = admin_client.get(reverse('admin:tish_galleryimage_changelist'))
    assert changelist.status_code == 200
    assert 'sort_order' in changelist.context['cl'].list_editable

    response = admin_client.post(reverse('admin:tish_galleryimage_change', args=[image.pk]), {
        'title': 'Лесное озеро', 'image_key': 'lake', 'layout_variant': 'portrait',
        'sort_order': 10, 'is_published': 'on',
    })
    assert response.status_code == 302
    image.refresh_from_db()
    assert (image.title, image.layout_variant, image.sort_order, image.is_published) == (
        'Лесное озеро', 'portrait', 10, True,
    )
    response = admin_client.post(reverse('admin:tish_galleryimage_delete', args=[image.pk]), {'post': 'yes'})
    assert response.status_code == 302
    assert not GalleryImage.objects.exists()
