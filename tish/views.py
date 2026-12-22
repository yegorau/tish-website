"""tish base views."""

from dataclasses import dataclass, asdict

from django.db import connection
from django.db.migrations.loader import MigrationLoader
from django.db.migrations.recorder import MigrationRecorder
from django.db.models import Prefetch
from django.http import HttpResponse, JsonResponse
from inertia import render

from tish.models import Cabin, GalleryImage, Service, SiteSettings, StayScenario, TerritoryPoint
from tish.serializers import (
    serialize_cabin_card,
    serialize_cabin_detail,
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


def index(request):
    """Главная: Hero, домики, пространство, сценарии, услуги, территория и галерея."""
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
        },
    )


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
