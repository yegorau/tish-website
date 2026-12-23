from datetime import timedelta

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from tish.models import BookingRequest, Cabin, CabinType, FAQItem, SiteSettings

pytestmark = pytest.mark.django_db
INERTIA = {'HTTP_X_INERTIA': 'true'}


@pytest.fixture
def booking_payload() -> dict[str, str]:
    return {'name': 'Тестовый гость', 'phone': '+1 (202) 555-0100', 'guests': '2', 'consent': '1'}


@pytest.fixture
def cabin() -> Cabin:
    cabin_type = CabinType.objects.create(name='Тип', slug='test-type')
    return Cabin.objects.create(name='Домик', slug='test-cabin', cabin_type=cabin_type, max_guests=4)


def index_props(client: Client) -> dict:
    return client.get(reverse('index'), **INERTIA).json()['props']


def post_booking(client: Client, payload: dict[str, str], **headers: str) -> dict:
    response = client.post(reverse('booking_request'), payload, **INERTIA, **headers)
    assert response.status_code == 303
    assert response['Location'] == reverse('index')
    return index_props(client)


def test_faq_props_include_published_items_in_order(client: Client) -> None:
    first = FAQItem.objects.create(question='Первый', answer='Ответ 1', sort_order=20)
    priority = FAQItem.objects.create(question='Выше', answer='Ответ 2', sort_order=10)
    last = FAQItem.objects.create(question='Последний', answer='Ответ 3', sort_order=20)
    FAQItem.objects.create(question='Черновик', answer='Скрыт', is_published=False)

    props = index_props(client)
    assert props['faq_items'] == [
        {'id': item.pk, 'question': item.question, 'answer': item.answer}
        for item in (priority, first, last)
    ]
    assert {'name', 'cabins', 'scenarios', 'services', 'territory_points', 'gallery_images'} <= props.keys()
    SiteSettings.objects.create(name='ТИШЬ', enable_faq=False)
    assert index_props(client)['faq_items'] == []


def test_empty_faq_and_booking_metadata(client: Client) -> None:
    props = index_props(client)
    assert props['faq_items'] == []
    assert props['booking_action'] == reverse('booking_request')
    assert props['booking_received'] is False
    assert props['errors'] == {}


def test_booking_prefills_only_published_cabin(client: Client, cabin: Cabin) -> None:
    hidden = Cabin.objects.create(
        name='Черновик', slug='hidden-cabin', cabin_type=cabin.cabin_type, max_guests=2, is_published=False,
    )
    for slug, expected in [(cabin.slug, cabin.slug), (hidden.slug, ''), ('unknown-cabin', ''), ('', '')]:
        response = client.get(reverse('index'), {'cabin': slug}, **INERTIA)
        assert response.json()['props']['booking_cabin'] == expected


def test_booking_rejects_guests_above_cabin_capacity(
    client: Client, booking_payload: dict[str, str], cabin: Cabin,
) -> None:
    result = post_booking(client, {**booking_payload, 'cabin': cabin.slug, 'guests': str(cabin.max_guests + 1)})
    assert set(result['errors']) == {'guests'}
    assert not BookingRequest.objects.exists()
    assert post_booking(client, {**booking_payload, 'cabin': cabin.slug, 'guests': str(cabin.max_guests)})[
        'booking_received'
    ] is True


def test_valid_booking_with_dates_and_cabin(
    client: Client, booking_payload: dict[str, str], cabin: Cabin
) -> None:
    today = timezone.localdate()
    tomorrow = today + timedelta(days=1)
    props = post_booking(client, {
        **booking_payload, 'cabin': cabin.slug, 'check_in': today.isoformat(),
        'check_out': tomorrow.isoformat(), 'comment': 'Тестовый комментарий',
        'status': BookingRequest.Status.CLOSED,
    })
    booking = BookingRequest.objects.get()
    assert booking.name == booking_payload['name']
    assert booking.phone == booking_payload['phone']
    assert booking.cabin == cabin
    assert (booking.check_in, booking.check_out) == (today, tomorrow)
    assert booking.guests == 2
    assert booking.comment == 'Тестовый комментарий'
    assert booking.consent is True
    assert booking.status == BookingRequest.Status.NEW
    assert booking.created_at is not None
    assert props['booking_received'] is True
    assert props['errors'] == {}
    assert booking.phone not in str(props)
    assert booking.name not in str(props)
    assert 'Тестовый комментарий' not in str(props)
    assert index_props(client)['booking_received'] is False
    assert BookingRequest.objects.count() == 1


def test_booking_without_optional_fields(client: Client, booking_payload: dict[str, str]) -> None:
    assert post_booking(client, booking_payload)['booking_received'] is True
    booking = BookingRequest.objects.get()
    assert (booking.cabin, booking.check_in, booking.check_out, booking.comment) == (None, None, None, '')


def test_all_required_fields_and_one_time_errors(client: Client) -> None:
    props = post_booking(client, {})
    assert set(props['errors']) == {'name', 'phone', 'guests', 'consent'}
    assert props['booking_received'] is False
    assert index_props(client)['errors'] == {}
    assert not BookingRequest.objects.exists()


@pytest.mark.parametrize(('field', 'value'), [
    ('name', '   '), ('name', 'я' * 121), ('name', 'тест\x00'),
    ('phone', '+123'), ('phone', 'abc 555-0123'), ('phone', '+1234567890123456'), ('phone', '1' * 41),
    ('guests', '0'), ('guests', '-1'), ('guests', '1.5'), ('guests', '∞'), ('guests', '32768'),
    ('comment', 'я' * 2001), ('cabin', 'missing'), ('cabin', 'a' * 65), ('consent', '0'),
])
def test_rejects_invalid_input(
    client: Client, booking_payload: dict[str, str], field: str, value: str
) -> None:
    props = post_booking(client, {**booking_payload, field: value})
    assert set(props['errors']) == {field}
    assert props['booking_received'] is False
    assert not BookingRequest.objects.exists()


@pytest.mark.parametrize(('check_in', 'check_out', 'errors'), [
    (0, None, {'check_out'}), (None, 1, {'check_in'}), (0, 0, {'check_out'}),
    (1, 0, {'check_out'}), (-1, 1, {'check_in'}), (-2, -1, {'check_in', 'check_out'}),
    ('bogus', 1, {'check_in'}), (0, '2026-02-30', {'check_out'}),
])
def test_rejects_invalid_dates(
    client: Client, booking_payload: dict[str, str], check_in: int | str | None,
    check_out: int | str | None, errors: set[str],
) -> None:
    today = timezone.localdate()
    dates = {
        field: (today + timedelta(days=value)).isoformat() if isinstance(value, int) else value
        for field, value in [('check_in', check_in), ('check_out', check_out)] if value is not None
    }
    assert set(post_booking(client, {**booking_payload, **dates})['errors']) == errors
    assert not BookingRequest.objects.exists()


def test_unpublished_cabin_rejected(client: Client, booking_payload: dict[str, str], cabin: Cabin) -> None:
    cabin.is_published = False
    cabin.save(update_fields=['is_published'])
    assert index_props(client)['cabins'] == []
    assert set(post_booking(client, {**booking_payload, 'cabin': cabin.slug})['errors']) == {'cabin'}
    assert not BookingRequest.objects.exists()


def test_booking_requires_csrf_and_post(booking_payload: dict[str, str]) -> None:
    client = Client(enforce_csrf_checks=True)
    url = reverse('booking_request')
    token = index_props(client)['csrf_token']
    assert client.get(url).status_code == 405
    assert client.post(url, booking_payload, **INERTIA).status_code == 403
    assert client.post(url, booking_payload, HTTP_X_CSRFTOKEN='invalid', **INERTIA).status_code == 403
    assert not BookingRequest.objects.exists()
    assert post_booking(client, booking_payload, HTTP_X_CSRFTOKEN=token)['booking_received'] is True
    assert BookingRequest.objects.count() == 1


def test_admin_lists_booking_and_allows_only_status_edit(
    admin_client: Client, booking_payload: dict[str, str], cabin: Cabin
) -> None:
    post_booking(admin_client, {**booking_payload, 'cabin': cabin.slug})
    booking = BookingRequest.objects.get()
    list_url = reverse('admin:tish_bookingrequest_changelist')
    assert Client().get(list_url).status_code == 302
    listing = admin_client.get(list_url, {'q': booking.phone, 'status__exact': 'new'})
    assert listing.status_code == 200
    assert list(listing.context['cl'].result_list) == [booking]
    assert admin_client.get(reverse('admin:tish_bookingrequest_add')).status_code == 403
    edit_url = reverse('admin:tish_bookingrequest_change', args=[booking.pk])
    assert admin_client.post(edit_url, {'status': 'contacted', 'phone': 'changed', '_save': '1'}).status_code == 302
    booking.refresh_from_db()
    assert booking.status == BookingRequest.Status.CONTACTED
    assert booking.phone == booking_payload['phone']
