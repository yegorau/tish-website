"""Загрузка демонстрационных данных «ТИШЬ».

Повторный запуск безопасен: записи обновляются по естественным ключам,
дубликаты не создаются.
"""

from argparse import ArgumentParser

from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.db import transaction

from tish import demo_data
from tish.models import (
    Amenity,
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


class Command(BaseCommand):
    help = 'Загружает демонстрационные данные. Повторный запуск не создаёт дубликаты.'

    def add_arguments(self, parser: ArgumentParser) -> None:
        modes = parser.add_mutually_exclusive_group()
        modes.add_argument('--gallery-only', action='store_true', help='Добавить только кадры галереи.')
        modes.add_argument(
            '--site-media-only', action='store_true',
            help='Заполнить медиаслоты опубликованных демозаписей без создания записей.'
        )

    @transaction.atomic
    def handle(self, *args: object, **options: object) -> None:
        if options.get('site_media_only'):
            self._fill_site_media()
            self._fill_gallery_media()
            self.stdout.write(self.style.SUCCESS('Медиаслоты демозаписей обработаны.'))
            return
        if not options.get('gallery_only'):
            self._seed_settings()
            self._seed_page_content()
            cabins = self._seed_cabins()
            self._seed_cabin_images(cabins)
            services = self._seed_services(cabins)
            self._seed_scenarios(cabins, services)
            self._seed_faq()
            self._seed_territory(cabins, services)
            self._fill_site_media()
        self._seed_gallery()
        self.stdout.write(self.style.SUCCESS('Демонстрационные данные загружены.'))

    def _fill_site_media(self) -> None:
        for slug, (key, path) in demo_data.SERVICE_PHOTOS.items():
            services = Service.objects.published().filter(slug=slug)
            empty_slot_keys = ['', key]
            legacy = demo_data.LEGACY_SERVICE_PLACEHOLDERS.get(slug)
            if legacy:
                old_key, old_path = legacy
                empty_slot_keys.append(old_key)
                if not default_storage.exists(old_path.removeprefix('media/')):
                    services.filter(
                        image_key=old_key, image_path__in=[old_path, f'/{old_path}'],
                    ).update(image_key=key, image_path=path)
            services.filter(image_path='', image_key__in=empty_slot_keys).update(image_key=key, image_path=path)

        scenario_photos = demo_data.SCENARIO_PHOTOS.copy()
        for slug, (key, cabin_slug) in demo_data.SCENARIO_COVER_CABINS.items():
            cover_path = CabinImage.objects.filter(
                cabin__slug=cabin_slug, cabin__is_published=True, cabin__cabin_type__is_published=True,
                is_cover=True,
            ).values_list('file_path', flat=True).first()
            if cover_path:
                scenario_photos[slug] = key, cover_path
        for slug, (key, path) in scenario_photos.items():
            StayScenario.objects.published().filter(
                slug=slug, image_path='', image_key__in=['', key],
            ).update(image_key=key, image_path=path)

        for item in demo_data.TERRITORY_POINTS:
            if item.get('asset_key'):
                TerritoryPoint.objects.published().filter(
                    slug=item['slug'], point_type=item['point_type'], asset_key='',
                ).update(asset_key=item['asset_key'])

    def _fill_gallery_media(self) -> None:
        for item in demo_data.GALLERY_IMAGES:
            GalleryImage.objects.published().filter(image_key=item['image_key'], image_path='').update(
                image_path=item['image_path'],
            )

    def _seed_gallery(self) -> None:
        for index, item in enumerate(demo_data.GALLERY_IMAGES, start=1):
            GalleryImage.objects.get_or_create(
                image_key=item['image_key'],
                defaults={
                    'title': item['title'],
                    'caption': item['caption'],
                    'image_path': item['image_path'],
                    'alt_text': item['alt_text'],
                    'layout_variant': item['layout_variant'],
                    'sort_order': index * 10,
                },
            )
        self._fill_gallery_media()

    def _seed_settings(self) -> None:
        SiteSettings.objects.update_or_create(
            key=SiteSettings.KEY, defaults=demo_data.SITE_SETTINGS
        )

    def _seed_page_content(self) -> None:
        # Только создание: записи, отредактированные владельцем, не перезаписываются.
        for item in demo_data.PAGE_CONTENT:
            PageContent.objects.get_or_create(key=item['key'], defaults=item)

    def _seed_amenities(self) -> dict[str, Amenity]:
        amenities: dict[str, Amenity] = {}
        for index, item in enumerate(demo_data.AMENITIES):
            amenity, _ = Amenity.objects.update_or_create(
                slug=item['slug'],
                defaults={'name': item['name'], 'icon': item['icon'], 'sort_order': index},
            )
            amenities[item['slug']] = amenity
        return amenities

    def _seed_cabins(self) -> dict[str, Cabin]:
        amenities = self._seed_amenities()
        cabins: dict[str, Cabin] = {}
        for index, item in enumerate(demo_data.CABINS):
            cabin_type, _ = CabinType.objects.update_or_create(
                slug=item['slug'],
                defaults={'name': item['name'], 'sort_order': index},
            )
            cabin, _ = Cabin.objects.update_or_create(
                slug=item['slug'],
                defaults={
                    'cabin_type': cabin_type,
                    'name': item['name'],
                    'max_guests': item['max_guests'],
                    'area_sqm': item['area_sqm'],
                    'price_from': item['price_from'],
                    'short_description': item['short_description'],
                    'description': item['description'],
                    'sort_order': index,
                    'price_is_demo': True,
                },
            )
            cabin.amenities.set(amenities[slug] for slug in item['amenities'])
            cabins[item['slug']] = cabin
        return cabins

    def _seed_cabin_images(self, cabins: dict[str, Cabin]) -> None:
        for index, item in enumerate(demo_data.CABIN_IMAGES):
            CabinImage.objects.get_or_create(
                asset_key=item['asset_key'],
                defaults={
                    'cabin': cabins[item['cabin']],
                    'file_path': item['file_path'],
                    'alt': item['alt'],
                    'category': item['category'],
                    'is_cover': item['is_cover'],
                    'sort_order': index,
                },
            )

    def _seed_services(self, cabins: dict[str, Cabin]) -> dict[str, Service]:
        services: dict[str, Service] = {}
        all_cabins = list(cabins.values())
        for index, item in enumerate(demo_data.SERVICES):
            defaults = {
                'name': item['name'],
                'description': item['description'],
                'price': item['price'],
                'price_type': item['price_type'],
                'sort_order': index,
            }
            service, _ = Service.objects.update_or_create(
                slug=item['slug'],
                defaults=defaults,
                create_defaults={**defaults, 'image_key': item.get('image_key', '')},
            )
            service.cabins.set(all_cabins)
            services[item['slug']] = service
        return services

    def _seed_scenarios(
        self, cabins: dict[str, Cabin], services: dict[str, Service]
    ) -> None:
        for index, item in enumerate(demo_data.SCENARIOS):
            scenario, _ = StayScenario.objects.update_or_create(
                slug=item['slug'],
                defaults={
                    'name': item['name'],
                    'short_description': item['short_description'],
                    'description': item['description'],
                    'sort_order': index,
                },
            )
            scenario.cabins.set(cabins[slug] for slug in item['cabins'])
            scenario.services.set(services[slug] for slug in item['services'])

    def _seed_faq(self) -> None:
        for index, item in enumerate(demo_data.FAQ):
            FAQItem.objects.update_or_create(
                question=item['question'],
                defaults={'answer': item['answer'], 'sort_order': index},
            )

    def _seed_territory(
        self, cabins: dict[str, Cabin], services: dict[str, Service]
    ) -> None:
        for index, item in enumerate(demo_data.TERRITORY_POINTS):
            cabin = None
            if cabin_slug := item.get('cabin'):
                cabin = cabins.get(cabin_slug)
            service = None
            if service_slug := item.get('service'):
                candidate = services.get(service_slug)
                # Связь с услугой — только если она существует и опубликована.
                if candidate is not None and candidate.is_published:
                    service = candidate
            TerritoryPoint.objects.update_or_create(
                slug=item['slug'],
                defaults={
                    'name': item['name'],
                    'point_type': item['point_type'],
                    'short_description': item['short_description'],
                    'x_percent': item['x_percent'],
                    'y_percent': item['y_percent'],
                    'cabin': cabin,
                    'service': service,
                    'sort_order': index,
                },
            )
