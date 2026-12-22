"""tish base views."""

from dataclasses import asdict

from django.db import connection
from django.db.migrations.loader import MigrationLoader
from django.db.migrations.recorder import MigrationRecorder
from django.db.models import Prefetch
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django.views.decorators.http import require_POST
from inertia import render

from tish.forms import BookingRequestForm
from tish.models import Cabin, FAQItem, GalleryImage, Service, SiteSettings, StayScenario, TerritoryPoint
from tish.serializers import (
    serialize_cabin_card,
    serialize_cabin_detail,
    serialize_faq_item,
    serialize_gallery_image,
    serialize_scenario_list,
    serialize_service,
    serialize_territory_point,
)


def healthcheck(request):
    """Healthcheck endpoint."""
    return HttpResponse("ok")


def liveness(request):
    """Liveness probe: process is up and can respond."""
    return JsonResponse({"status": "alive"})


def readiness(request):
    """Readiness probe: process can serve traffic (DB reachable, migrations applied)."""
    try:
        connection.ensure_connection()
        recorder = MigrationRecorder.Migration.objects
        applied = set(recorder.values_list('app', 'name'))
        loader = MigrationLoader(connection)
        pending = [
            key for key in loader.graph.leaf_nodes()
            if key not in applied
        ]
        if pending:
            return JsonResponse(
                {"status": "not_ready", "error": f"pending migrations: {pending}"},
                status=503,
            )
    except Exception as exc:
        return JsonResponse({"status": "not_ready", "error": str(exc)}, status=503)
    return JsonResponse({"status": "ready"})


BOOKING_RESULT_KEY = 'booking_request_result'


@never_cache
def index(request: HttpRequest) -> HttpResponse:
    """Главная страница и результат отправки формы заявки."""
    cabins = (
        Cabin.objects.published()
        .select_related('cabin_type')
        .prefetch_related('images', 'amenities')
    )
    scenarios = StayScenario.objects.published().prefetch_related(
        Prefetch(
            'cabins',
            queryset=Cabin.objects.published()
            .select_related('cabin_type')
            .prefetch_related('images', 'amenities'),
        ),
        Prefetch('services', queryset=Service.objects.published()),
    )
    services = Service.objects.published()
    territory_points = TerritoryPoint.objects.published().select_related(
        'cabin', 'service'
    )
    gallery_images = (
        [] if SiteSettings.objects.filter(key=SiteSettings.KEY, enable_gallery=False).exists()
        else [asdict(serialize_gallery_image(image)) for image in GalleryImage.objects.published()]
    )
    faq_items = (
        [] if SiteSettings.objects.filter(key=SiteSettings.KEY, enable_faq=False).exists()
        else [asdict(serialize_faq_item(item)) for item in FAQItem.objects.published()]
    )
    booking_result = request.session.pop(BOOKING_RESULT_KEY, {})
    return render(
        request,
        'Index',
        props={
            'name': 'Tish',
            'cabins': [asdict(serialize_cabin_card(cabin)) for cabin in cabins],
            'scenarios': [asdict(serialize_scenario_list(s)) for s in scenarios],
            'services': [asdict(serialize_service(s)) for s in services],
            'territory_points': [
                asdict(serialize_territory_point(p)) for p in territory_points
            ],
            'gallery_images': gallery_images,
            'faq_items': faq_items,
            'booking_action': reverse('booking_request'),
            'booking_received': booking_result.get('received', False),
            'csrf_token': get_token(request),
            'errors': booking_result.get('errors', {}),
        },
    )


@sensitive_post_parameters()
@sensitive_variables('form')
@require_POST
@csrf_protect
def booking_request(request: HttpRequest) -> HttpResponse:
    form = BookingRequestForm(request.POST)
    if form.is_valid():
        form.save()
        result = {'received': True}
    else:
        # Keep only validation messages, never the submitted fields, across the redirect.
        result = {'errors': {field: errors[0] for field, errors in form.errors.items()}}
    request.session[BOOKING_RESULT_KEY] = result
    response = redirect('index')
    response.status_code = 303
    return response


def cabins_index(request):
    """Каталог домиков: карточки всех опубликованных домов."""
    cabins = (
        Cabin.objects.published()
        .select_related('cabin_type')
        .prefetch_related('images', 'amenities')
    )
    return render(
        request,
        'Cabins/Index',
        props={'cabins': [asdict(serialize_cabin_card(cabin)) for cabin in cabins]},
    )


def cabin_detail(request, slug: str):
    """Страница домика. Неизвестный или неопубликованный slug → 404."""
    cabin = (
        Cabin.objects.published()
        .select_related('cabin_type')
        .prefetch_related('images', 'amenities', 'services', 'scenarios')
        .filter(slug=slug)
        .first()
    )
    if cabin is None:
        response = render(request, 'Errors/NotFound', props={'slug': slug})
        response.status_code = 404
        return response
    return render(
        request,
        'Cabins/Show',
        props={'cabin': asdict(serialize_cabin_detail(cabin))},
    )
