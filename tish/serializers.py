"""Сериализация моделей в Inertia-пропсы.

Контракт данных для frontend описан в docs/FRONTEND_DATA_CONTRACT.md.
Только опубликованные связанные сущности (Amenity, Service, StayScenario)
попадают в пропсы; CabinImage публикации не имеет и передаётся целиком.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from urllib.parse import urlsplit

from django.urls import reverse

from tish.demo_data import PHOTO_ALTS, TERRITORY_PHOTOS
from tish.models import (
    Amenity,
    Cabin,
    CabinImage,
    FAQItem,
    GalleryImage,
    PageContent,
    Service,
    SiteSettings,
    StayScenario,
    TerritoryPoint,
)


def _uploaded_url(image_field) -> str:
    """Публичный URL загруженного через Admin файла, либо пустая строка."""
    name = getattr(image_field, 'name', '') or ''
    return image_field.url if name else ''


def _public_link(value: str, *, allow_local: bool = False) -> str:
    value = value.strip()
    if not value or '\\' in value or any(char.isspace() or not char.isprintable() for char in value):
        return ''
    if allow_local and (value.startswith('#') or (value.startswith('/') and not value.startswith('//'))):
        return value
    try:
        parts = urlsplit(value)
        if parts.scheme in {'http', 'https'} and parts.hostname and parts.username is None:
            return value
    except ValueError:
        pass
    return ''


@dataclass(frozen=True)
class SiteSettingsData:
    name: str
    slogan: str
    description: str
    phone: str
    email: str
    address: str
    telegram_url: str
    whatsapp_url: str
    meta_title: str
    meta_description: str
    logo_url: str
    favicon_url: str
    enable_about: bool
    enable_scenarios: bool
    enable_services: bool
    enable_territory: bool
    enable_gallery: bool
    enable_faq: bool


def serialize_site_settings(site: SiteSettings) -> SiteSettingsData:
    return SiteSettingsData(
        name=site.name,
        slogan=site.slogan,
        description=site.description,
        phone=site.phone,
        email=site.email,
        address=site.address,
        telegram_url=_public_link(site.telegram),
        whatsapp_url=_public_link(site.whatsapp),
        meta_title=site.meta_title,
        meta_description=site.meta_description,
        logo_url=_uploaded_url(site.logo),
        favicon_url=_uploaded_url(site.favicon),
        enable_about=site.enable_about,
        enable_scenarios=site.enable_scenarios,
        enable_services=site.enable_services,
        enable_territory=site.enable_territory,
        enable_gallery=site.enable_gallery,
        enable_faq=site.enable_faq,
    )


@dataclass(frozen=True)
class PageContentItemData:
    title: str
    text: str


@dataclass(frozen=True)
class PageContentData:
    eyebrow: str
    title: str
    title_continuation: str
    subtitle: str
    body: str
    cta_label: str
    cta_url: str
    secondary_cta_label: str
    secondary_cta_url: str
    items: list[PageContentItemData]


def serialize_page_content(block: PageContent) -> PageContentData:
    items = []
    if isinstance(block.items, list):
        for item in block.items[:PageContent.MAX_ITEMS]:
            if not isinstance(item, dict):
                continue
            title, text = item.get('title'), item.get('text', '')
            if isinstance(title, str) and title.strip() and isinstance(text, str):
                items.append(PageContentItemData(title=title, text=text))
    return PageContentData(
        eyebrow=block.eyebrow,
        title=block.title,
        title_continuation=block.title_continuation,
        subtitle=block.subtitle,
        body=block.body,
        cta_label=block.cta_label,
        cta_url=_public_link(block.cta_url, allow_local=True),
        secondary_cta_label=block.secondary_cta_label,
        secondary_cta_url=_public_link(block.secondary_cta_url, allow_local=True),
        items=items,
    )


@dataclass(frozen=True)
class AmenityData:
    slug: str
    name: str
    icon: str


@dataclass(frozen=True)
class CabinTypeData:
    slug: str
    name: str


@dataclass(frozen=True)
class ImageData:
    asset_key: str
    file_path: str
    alt: str
    category: str
    is_cover: bool


@dataclass(frozen=True)
class ServiceData:
    slug: str
    name: str
    description: str
    price: str | None  # десятичная строка "3500.00" или None
    price_type: str  # fixed | per_person | per_hour | free
    image_key: str
    image_path: str
    image_alt: str = ''


@dataclass(frozen=True)
class ScenarioData:
    slug: str
    name: str
    short_description: str
    description: str
    image_key: str
    image_path: str


@dataclass(frozen=True)
class CabinCardData:
    """Карточка домика для каталога /cabins/."""

    slug: str
    name: str
    short_description: str
    max_guests: int
    area_sqm: int | None
    price_from: str | None  # десятичная строка "7500.00" или None
    price_is_demo: bool
    url: str
    cabin_type: CabinTypeData
    cover: ImageData | None
    amenities: list[AmenityData]


@dataclass(frozen=True)
class CabinDetailData(CabinCardData):
    """Страница домика /cabins/<slug>/."""

    description: str
    images: list[ImageData]
    services: list[ServiceData]
    scenarios: list[ScenarioData]
    meta_title: str
    meta_description: str


@dataclass(frozen=True)
class ScenarioListData:
    """Сценарий отдыха для списка на главной странице (этап 5.2)."""

    id: int
    slug: str
    name: str
    short_description: str
    description: str
    image_key: str
    image_path: str
    cabins: list[CabinCardData]
    services: list[ServiceData]
    image_alt: str = ''


@dataclass(frozen=True)
class TerritoryCabinData:
    """Минимальные сведения о домике для точки территории (этап 6.1)."""

    slug: str
    name: str
    url: str


@dataclass(frozen=True)
class TerritoryServiceData:
    """Минимальные сведения об услуге для точки территории (этап 6.1)."""

    slug: str
    name: str
    price: str | None  # десятичная строка "3500.00" или None
    price_type: str  # fixed | per_person | per_hour | free


@dataclass(frozen=True)
class TerritoryPointData:
    """Точка схематичной карты территории для главной страницы (этап 6.1)."""

    id: int
    slug: str
    name: str
    point_type: str  # cabin | sauna | campfire | parking | pier | other
    short_description: str
    x_percent: float  # 0–100, нормализованная координата схемы
    y_percent: float  # 0–100, нормализованная координата схемы
    asset_key: str
    cabin: TerritoryCabinData | None
    service: TerritoryServiceData | None
    image_path: str = ''
    image_alt: str = ''


@dataclass(frozen=True)
class GalleryImageData:
    id: int
    title: str
    caption: str
    image_key: str
    image_path: str
    alt_text: str
    layout_variant: str


def serialize_gallery_image(image: GalleryImage) -> GalleryImageData:
    return GalleryImageData(
        id=image.pk,
        title=image.title,
        caption=image.caption,
        image_key=image.image_key,
        image_path=_uploaded_url(image.image) or image.image_path,
        alt_text=image.alt_text,
        layout_variant=image.layout_variant,
    )


@dataclass(frozen=True)
class FAQItemData:
    id: int
    question: str
    answer: str


def serialize_faq_item(item: FAQItem) -> FAQItemData:
    return FAQItemData(id=item.pk, question=item.question, answer=item.answer)


def _price(value: Decimal | None) -> str | None:
    return str(value) if value is not None else None


def serialize_amenity(amenity: Amenity) -> AmenityData:
    return AmenityData(slug=amenity.slug, name=amenity.name, icon=amenity.icon)


def serialize_image(image: CabinImage) -> ImageData:
    # Загруженный через Admin файл имеет приоритет над зарезервированным путём.
    return ImageData(
        asset_key=image.asset_key,
        file_path=_uploaded_url(image.image) or image.file_path,
        alt=image.alt,
        category=image.category,
        is_cover=image.is_cover,
    )


def serialize_service(service: Service) -> ServiceData:
    image_path = _uploaded_url(service.image) or service.image_path
    return ServiceData(
        slug=service.slug,
        name=service.name,
        description=service.description,
        price=_price(service.price),
        price_type=service.price_type,
        image_key=service.image_key,
        image_path=image_path,
        image_alt=PHOTO_ALTS.get(image_path, ''),
    )


def serialize_scenario(scenario: StayScenario) -> ScenarioData:
    return ScenarioData(
        slug=scenario.slug,
        name=scenario.name,
        short_description=scenario.short_description,
        description=scenario.description,
        image_key=scenario.image_key,
        image_path=_uploaded_url(scenario.image) or scenario.image_path,
    )


def serialize_scenario_list(scenario: StayScenario) -> ScenarioListData:
    """Сценарий для списка на главной: со связанными опубликованными домиками и услугами.

    Вызывающий код обязан prefetch-нуть `cabins` (опубликованные, с типом,
    изображениями и удобствами) и `services` (опубликованные) — иначе фильтрация
    публикации не применится.
    """
    image_path = _uploaded_url(scenario.image) or scenario.image_path
    return ScenarioListData(
        id=scenario.pk,
        slug=scenario.slug,
        name=scenario.name,
        short_description=scenario.short_description,
        description=scenario.description,
        image_key=scenario.image_key,
        image_path=image_path,
        cabins=[serialize_cabin_card(cabin) for cabin in scenario.cabins.all()],
        services=[serialize_service(s) for s in scenario.services.all()],
        image_alt=PHOTO_ALTS.get(image_path, ''),
    )


def serialize_territory_point(
    point: TerritoryPoint, *, covers_by_cabin_id: Mapping[int, ImageData | None] | None = None,
) -> TerritoryPointData:
    """Точка территории: связанные домик/услуга включаются только при публикации.

    Координаты сериализуются float (0–100) — это не деньги, точность 2 знака.
    """
    cabin_data = None
    service_data = None
    image_path = ''
    image_alt = ''

    cabin = point.cabin
    service = point.service
    if cabin is not None and cabin.is_published and cabin.cabin_type.is_published:
        cabin_data = TerritoryCabinData(
            slug=cabin.slug,
            name=cabin.name,
            url=reverse('cabin_detail', kwargs={'slug': cabin.slug}),
        )
        cover = _cover(cabin) if covers_by_cabin_id is None else covers_by_cabin_id.get(cabin.pk)
        if cover:
            image_path = cover.file_path
            image_alt = cover.alt if image_path else ''
    if service is not None and service.is_published:
        service_data = TerritoryServiceData(
            slug=service.slug,
            name=service.name,
            price=_price(service.price),
            price_type=service.price_type,
        )
        if point.point_type == 'sauna':
            image_path = _uploaded_url(service.image) or service.image_path
            image_alt = PHOTO_ALTS.get(image_path, point.name if image_path else '')
    if point.asset_key in TERRITORY_PHOTOS:
        image_path = TERRITORY_PHOTOS[point.asset_key]
        image_alt = PHOTO_ALTS[image_path]
    # Файл, загруженный непосредственно на точку, имеет наивысший приоритет.
    uploaded = _uploaded_url(point.image)
    if uploaded:
        image_path = uploaded
        image_alt = image_alt or point.name

    return TerritoryPointData(
        id=point.pk,
        slug=point.slug,
        name=point.name,
        point_type=point.point_type,
        short_description=point.short_description,
        x_percent=float(point.x_percent),
        y_percent=float(point.y_percent),
        asset_key=point.asset_key,
        cabin=cabin_data,
        service=service_data,
        image_path=image_path,
        image_alt=image_alt,
    )


def _cover(cabin: Cabin) -> ImageData | None:
    image = next((img for img in cabin.images.all() if img.is_cover), None)
    return serialize_image(image) if image is not None else None


def serialize_cabin_card(cabin: Cabin) -> CabinCardData:
    return CabinCardData(
        slug=cabin.slug,
        name=cabin.name,
        short_description=cabin.short_description,
        max_guests=cabin.max_guests,
        area_sqm=cabin.area_sqm,
        price_from=_price(cabin.price_from),
        price_is_demo=cabin.price_is_demo,
        url=reverse('cabin_detail', kwargs={'slug': cabin.slug}),
        cabin_type=CabinTypeData(slug=cabin.cabin_type.slug, name=cabin.cabin_type.name),
        cover=_cover(cabin),
        amenities=[serialize_amenity(a) for a in cabin.amenities.all() if a.is_published],
    )


def serialize_cabin_detail(cabin: Cabin) -> CabinDetailData:
    card = serialize_cabin_card(cabin)
    return CabinDetailData(
        slug=card.slug,
        name=card.name,
        short_description=card.short_description,
        max_guests=card.max_guests,
        area_sqm=card.area_sqm,
        price_from=card.price_from,
        price_is_demo=card.price_is_demo,
        url=card.url,
        cabin_type=card.cabin_type,
        cover=card.cover,
        amenities=card.amenities,
        description=cabin.description,
        images=[serialize_image(img) for img in cabin.images.all()],
        services=[serialize_service(s) for s in cabin.services.filter(is_published=True)],
        scenarios=[
            serialize_scenario(s) for s in cabin.scenarios.filter(is_published=True)
        ],
        meta_title=cabin.meta_title,
        meta_description=cabin.meta_description,
    )
