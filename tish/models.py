"""Доменные модели глэмпинга «ТИШЬ».

Источник требований — SPEC.md §8. Медиа-модели хранят метаданные и зарезервированные
пути из ASSET_MANIFEST.md, а также (с этапа CMS 2) загруженные через Admin файлы —
опциональные ImageField-поля с валидацией содержимого.
"""

import os
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.deconstruct import deconstructible
from PIL import Image

# Максимальный размер загружаемого изображения, байт (настраивается в settings).
DEFAULT_IMAGE_MAX_BYTES = 10 * 1024 * 1024
# Поддерживаемые растровые форматы. SVG и прочие исполняемые файлы не принимаются.
ALLOWED_IMAGE_FORMATS = {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp'}


def _image_max_bytes() -> int:
    return int(getattr(settings, 'TISH_IMAGE_MAX_UPLOAD_BYTES', DEFAULT_IMAGE_MAX_BYTES))


def validate_uploaded_image(value) -> None:
    """Проверяет фактический тип, целостность и размер загружаемого изображения."""
    if not value:
        return
    if value.size > _image_max_bytes():
        raise ValidationError(
            f'Размер файла превышает допустимый '
            f'({_image_max_bytes() // (1024 * 1024)} МБ).'
        )
    try:
        value.seek(0)
        with Image.open(value) as image:
            image.verify()
    except Exception:
        raise ValidationError(
            'Файл не является корректным изображением или повреждён.'
        ) from None
    try:
        value.seek(0)
        with Image.open(value) as image:
            image_format = image.format
    except Exception:
        raise ValidationError('Не удалось определить формат изображения.') from None
    if image_format not in ALLOWED_IMAGE_FORMATS:
        allowed = ', '.join(ALLOWED_IMAGE_FORMATS)
        raise ValidationError(
            f'Формат «{image_format or "неизвестен"}» не поддерживается. '
            f'Допустимые форматы: {allowed}.'
        )


@deconstructible
class UploadTo:
    """Безопасное уникальное имя файла: uuid + расширение из разрешённого списка.

    Пользовательское имя файла никогда не используется — исключаются path traversal
    и перезапись чужих файлов внутри MEDIA_ROOT.
    """

    def __init__(self, subdir: str) -> None:
        self.subdir = subdir

    def __call__(self, instance, filename: str) -> str:
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_IMAGE_FORMATS.values():
            ext = '.png'
        return f'{self.subdir}/{uuid.uuid4().hex}{ext}'

    def __eq__(self, other) -> bool:
        return isinstance(other, UploadTo) and other.subdir == self.subdir


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Изменено')

    class Meta:
        abstract = True


class PublishableQuerySet(models.QuerySet):
    def published(self) -> 'PublishableQuerySet':
        return self.filter(is_published=True)


class PublishableModel(TimeStampedModel):
    is_published = models.BooleanField(default=True, verbose_name='Опубликовано')
    sort_order = models.PositiveIntegerField(default=0, verbose_name='Порядок сортировки')

    objects = PublishableQuerySet.as_manager()

    class Meta:
        abstract = True
        ordering = ['sort_order', 'id']


class SiteSettings(TimeStampedModel):
    """Настройки объекта и бренда. Одна запись (синглтон)."""

    KEY = 'default'

    key = models.CharField(max_length=32, unique=True, default=KEY, verbose_name='Ключ')
    name = models.CharField(max_length=120, verbose_name='Название')
    slogan = models.CharField(max_length=200, blank=True, verbose_name='Слоган')
    description = models.TextField(blank=True, verbose_name='Описание')
    phone = models.CharField(max_length=32, blank=True, verbose_name='Телефон')
    email = models.EmailField(blank=True, verbose_name='Email')
    address = models.CharField(max_length=255, blank=True, verbose_name='Адрес')
    telegram = models.CharField(max_length=120, blank=True, verbose_name='Telegram')
    whatsapp = models.CharField(max_length=120, blank=True, verbose_name='WhatsApp')
    meta_title = models.CharField(max_length=200, blank=True, verbose_name='SEO title')
    meta_description = models.TextField(blank=True, verbose_name='SEO description')
    logo = models.ImageField(
        upload_to=UploadTo('brand'),
        blank=True,
        validators=[validate_uploaded_image],
        verbose_name='Логотип',
        help_text='Файл бренда. Подключение в шапке сайта — этап CMS 3.',
    )
    favicon = models.ImageField(
        upload_to=UploadTo('brand'),
        blank=True,
        validators=[validate_uploaded_image],
        verbose_name='Favicon',
        help_text='Иконка сайта. Подключение в HTML — этап CMS 3.',
    )
    enable_services = models.BooleanField(default=True, verbose_name='Показывать услуги')
    enable_scenarios = models.BooleanField(default=True, verbose_name='Показывать сценарии')
    enable_gallery = models.BooleanField(default=True, verbose_name='Показывать галерею')
    enable_faq = models.BooleanField(default=True, verbose_name='Показывать FAQ')
    enable_about = models.BooleanField(default=True, verbose_name='Показывать «О пространстве»')
    enable_territory = models.BooleanField(default=True, verbose_name='Показывать территорию')

    class Meta:
        verbose_name = 'Настройки сайта'
        verbose_name_plural = 'Настройки сайта'

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        if SiteSettings.objects.exclude(pk=self.pk).filter(key=self.key).exists():
            raise ValidationError({'key': 'Запись с таким ключом уже существует.'})

    @classmethod
    def get_solo(cls) -> 'SiteSettings':
        settings, _ = cls.objects.get_or_create(key=cls.KEY)
        return settings

    def save(self, *args, **kwargs) -> None:
        self.pk = 1
        self.key = self.KEY
        super().save(*args, **kwargs)


class CabinType(PublishableModel):
    """Тип размещения (архитектура): А-фрейм, Барнхаус и т. п."""

    name = models.CharField(max_length=120, verbose_name='Название')
    slug = models.SlugField(max_length=64, unique=True, verbose_name='Slug')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta(PublishableModel.Meta):
        verbose_name = 'Тип размещения'
        verbose_name_plural = 'Типы размещения'

    def __str__(self) -> str:
        return self.name


class Amenity(PublishableModel):
    """Удобство домика."""

    ICON_CHOICES = [
        ('wifi', 'Wi-Fi'),
        ('view', 'Панорамные окна'),
        ('fire', 'Печь / камин'),
        ('shower', 'Душ'),
        ('kitchen', 'Кухня'),
        ('bbq', 'Мангал / барбекю'),
        ('parking', 'Парковка'),
        ('conditioner', 'Кондиционер'),
        ('terrace', 'Терраса'),
        ('firewood', 'Костровая зона'),
    ]

    name = models.CharField(max_length=120, verbose_name='Название')
    slug = models.SlugField(max_length=64, unique=True, verbose_name='Slug')
    icon = models.CharField(
        max_length=32, choices=ICON_CHOICES, default='view', verbose_name='Иконка'
    )

    class Meta(PublishableModel.Meta):
        verbose_name = 'Удобство'
        verbose_name_plural = 'Удобства'

    def __str__(self) -> str:
        return self.name


class Cabin(PublishableModel):
    """Домик."""

    cabin_type = models.ForeignKey(
        CabinType,
        on_delete=models.PROTECT,
        related_name='cabins',
        verbose_name='Тип размещения',
    )
    name = models.CharField(max_length=120, verbose_name='Название')
    slug = models.SlugField(max_length=64, unique=True, verbose_name='Slug')
    short_description = models.CharField(max_length=255, blank=True, verbose_name='Краткое описание')
    description = models.TextField(blank=True, verbose_name='Развёрнутое описание')
    max_guests = models.PositiveSmallIntegerField(verbose_name='Макс. гостей')
    area_sqm = models.PositiveIntegerField(null=True, blank=True, verbose_name='Площадь, м²')
    price_from = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Цена «от»',
        help_text='Ориентировочная цена за сутки. Демонстрационные значения — тестовые.',
    )
    price_is_demo = models.BooleanField(default=True, verbose_name='Демонстрационная цена')
    amenities = models.ManyToManyField(
        Amenity, related_name='cabins', blank=True, verbose_name='Удобства'
    )
    meta_title = models.CharField(max_length=200, blank=True, verbose_name='SEO title')
    meta_description = models.TextField(blank=True, verbose_name='SEO description')

    class Meta(PublishableModel.Meta):
        verbose_name = 'Домик'
        verbose_name_plural = 'Домики'

    def __str__(self) -> str:
        return self.name

    @property
    def cover(self) -> 'CabinImage | None':
        return self.images.filter(is_cover=True).first()


class CabinImage(TimeStampedModel):
    """Изображение домика: пока только метаданные и путь к будущему ассету."""

    CATEGORY_CHOICES = [
        ('exterior', 'Экстерьер'),
        ('interior', 'Интерьер'),
        ('territory', 'Территория'),
        ('evening', 'Вечер'),
    ]

    cabin = models.ForeignKey(
        Cabin, on_delete=models.CASCADE, related_name='images', verbose_name='Домик'
    )
    image = models.ImageField(
        upload_to=UploadTo('cabins'),
        blank=True,
        validators=[validate_uploaded_image],
        verbose_name='Загруженный файл',
        help_text='Фотография, загруженная через Admin. Имеет приоритет над путём из ASSET_MANIFEST.md.',
    )
    asset_key = models.SlugField(max_length=80, unique=True, verbose_name='Ключ ассета')
    file_path = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Путь к файлу',
        help_text='Зарезервированный путь из ASSET_MANIFEST.md; файл появится после поставки медиа.',
    )
    alt = models.CharField(max_length=255, blank=True, verbose_name='Alt-текст')
    category = models.CharField(
        max_length=32, choices=CATEGORY_CHOICES, default='exterior', verbose_name='Категория'
    )
    is_cover = models.BooleanField(default=False, verbose_name='Обложка')
    sort_order = models.PositiveIntegerField(default=0, verbose_name='Порядок сортировки')

    class Meta:
        verbose_name = 'Изображение домика'
        verbose_name_plural = 'Изображения домиков'
        ordering = ['sort_order', 'id']

    def __str__(self) -> str:
        return f'{self.cabin} — {self.asset_key}'

    def clean(self) -> None:
        if self.is_cover:
            duplicates = CabinImage.objects.filter(
                cabin=self.cabin, is_cover=True
            ).exclude(pk=self.pk)
            if duplicates.exists():
                raise ValidationError({'is_cover': 'У домика уже есть обложка.'})


class Service(PublishableModel):
    """Дополнительная услуга."""

    PRICE_TYPE_CHOICES = [
        ('fixed', 'Фиксированная'),
        ('per_person', 'За человека'),
        ('per_hour', 'За час'),
        ('free', 'Бесплатно'),
    ]

    name = models.CharField(max_length=120, verbose_name='Название')
    slug = models.SlugField(max_length=64, unique=True, verbose_name='Slug')
    description = models.TextField(blank=True, verbose_name='Описание')
    price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Цена'
    )
    price_type = models.CharField(
        max_length=32, choices=PRICE_TYPE_CHOICES, default='fixed', verbose_name='Тип цены'
    )
    cabins = models.ManyToManyField(
        Cabin, related_name='services', blank=True, verbose_name='Домики'
    )
    image = models.ImageField(
        upload_to=UploadTo('services'),
        blank=True,
        validators=[validate_uploaded_image],
        verbose_name='Загруженное изображение',
        help_text='Имеет приоритет над полем «Путь к изображению».',
    )
    image_key = models.SlugField(max_length=80, blank=True, verbose_name='Ключ ассета')
    image_path = models.CharField(max_length=255, blank=True, verbose_name='Путь к изображению')

    class Meta(PublishableModel.Meta):
        verbose_name = 'Дополнительная услуга'
        verbose_name_plural = 'Дополнительные услуги'

    def __str__(self) -> str:
        return self.name


class StayScenario(PublishableModel):
    """Сценарий отдыха."""

    name = models.CharField(max_length=120, verbose_name='Название')
    slug = models.SlugField(max_length=64, unique=True, verbose_name='Slug')
    short_description = models.CharField(max_length=255, blank=True, verbose_name='Краткое описание')
    description = models.TextField(blank=True, verbose_name='Описание')
    cabins = models.ManyToManyField(
        Cabin, related_name='scenarios', blank=True, verbose_name='Подходящие домики'
    )
    services = models.ManyToManyField(
        Service, related_name='scenarios', blank=True, verbose_name='Рекомендуемые услуги'
    )
    image = models.ImageField(
        upload_to=UploadTo('scenarios'),
        blank=True,
        validators=[validate_uploaded_image],
        verbose_name='Загруженное изображение',
        help_text='Имеет приоритет над полем «Путь к изображению».',
    )
    image_key = models.SlugField(max_length=80, blank=True, verbose_name='Ключ ассета')
    image_path = models.CharField(max_length=255, blank=True, verbose_name='Путь к изображению')

    class Meta(PublishableModel.Meta):
        verbose_name = 'Сценарий отдыха'
        verbose_name_plural = 'Сценарии отдыха'

    def __str__(self) -> str:
        return self.name


class TerritoryPoint(PublishableModel):
    """Интерактивная точка схематичной карты территории (SPEC §6, «Территория»).

    Координаты x_percent / y_percent — нормализованные проценты схемы (0–100),
    независимые от размера экрана: точка сохраняет положение при масштабировании.
    """

    TYPE_CHOICES = [
        ('cabin', 'Домик'),
        ('sauna', 'Баня'),
        ('campfire', 'Костровая зона'),
        ('parking', 'Парковка'),
        ('pier', 'Причал'),
        ('other', 'Другое'),
    ]

    CABIN_TYPE = 'cabin'
    SAUNA_TYPE = 'sauna'

    slug = models.SlugField(max_length=64, unique=True, verbose_name='Slug')
    name = models.CharField(max_length=120, verbose_name='Название')
    point_type = models.CharField(
        max_length=32, choices=TYPE_CHOICES, default='other', verbose_name='Тип объекта'
    )
    short_description = models.CharField(
        max_length=255, blank=True, verbose_name='Краткое описание'
    )
    x_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='X, %',
        help_text='Горизонтальная координата на схеме территории, 0–100 %.',
    )
    y_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='Y, %',
        help_text='Вертикальная координата на схеме территории, 0–100 %.',
    )
    cabin = models.ForeignKey(
        Cabin,
        on_delete=models.SET_NULL,
        related_name='territory_points',
        null=True,
        blank=True,
        verbose_name='Домик',
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        related_name='territory_points',
        null=True,
        blank=True,
        verbose_name='Услуга',
    )
    image = models.ImageField(
        upload_to=UploadTo('territory'),
        blank=True,
        validators=[validate_uploaded_image],
        verbose_name='Загруженное изображение',
        help_text='Фотография точки, загруженная через Admin. Имеет приоритет над медиа из связей и asset_key.',
    )
    asset_key = models.SlugField(
        max_length=80,
        blank=True,
        verbose_name='Ключ ассета',
        help_text='Ключ будущего изображения точки из ASSET_MANIFEST.md.',
    )

    class Meta(PublishableModel.Meta):
        verbose_name = 'Точка территории'
        verbose_name_plural = 'Точки территории'

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        errors: dict[str, list[ValidationError]] = {}
        if self.point_type == self.CABIN_TYPE:
            if self.cabin is None:
                errors.setdefault('cabin', []).append(
                    ValidationError('Для точки типа «Домик» укажите связанный домик.')
                )
            if self.service is not None:
                errors.setdefault('service', []).append(
                    ValidationError('Точка домика не может ссылаться на услугу.')
                )
        elif self.point_type == self.SAUNA_TYPE:
            if self.service is None:
                errors.setdefault('service', []).append(
                    ValidationError('Для точки типа «Баня» укажите связанную услугу.')
                )
            if self.cabin is not None:
                errors.setdefault('cabin', []).append(
                    ValidationError('Точка бани не может ссылаться на домик.')
                )
        else:
            if self.cabin is not None:
                errors.setdefault('cabin', []).append(
                    ValidationError(
                        'Связь с домиком допустима только для точек типа «Домик».'
                    )
                )
            if self.service is not None:
                errors.setdefault('service', []).append(
                    ValidationError(
                        'Связь с услугой допустима только для точек типа «Баня».'
                    )
                )
        if errors:
            raise ValidationError(errors)


class GalleryImage(PublishableModel):
    class Layout(models.TextChoices):
        WIDE = 'wide', 'Широкий (16:9)'
        PORTRAIT = 'portrait', 'Вертикальный (3:4)'
        STANDARD = 'standard', 'Стандартный (4:3)'

    title = models.CharField(max_length=120, verbose_name='Название')
    caption = models.TextField(blank=True, verbose_name='Подпись')
    image = models.ImageField(
        upload_to=UploadTo('gallery'),
        blank=True,
        validators=[validate_uploaded_image],
        verbose_name='Загруженный файл',
        help_text='Имеет приоритет над полем «Путь к изображению».',
    )
    image_key = models.SlugField(max_length=80, unique=True, verbose_name='Ключ ассета')
    image_path = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Путь к изображению',
        help_text='Путь на сайте, например /media/assets/gallery/architecture.webp. '
        'Пустой путь показывает медиазаглушку.',
    )
    alt_text = models.CharField(max_length=255, blank=True, verbose_name='Alt-текст')
    layout_variant = models.CharField(
        max_length=8, choices=Layout.choices, default=Layout.STANDARD, verbose_name='Формат кадра'
    )

    class Meta(PublishableModel.Meta):
        verbose_name = 'Кадр галереи'
        verbose_name_plural = 'Галерея'

    def __str__(self) -> str:
        return self.title


class FAQItem(PublishableModel):
    """Вопрос из раздела FAQ / правил."""

    question = models.CharField(max_length=255, verbose_name='Вопрос')
    answer = models.TextField(verbose_name='Ответ')

    class Meta(PublishableModel.Meta):
        verbose_name = 'Вопрос FAQ'
        verbose_name_plural = 'FAQ'

    def __str__(self) -> str:
        return self.question


class PageContent(PublishableModel):
    """Управляемый блок текстового содержимого страницы или секции (SPEC §9).

    Один экземпляр — один смысловой блок (Hero, «О пространстве», заголовок
    галереи и т. п.). Индивидуальные данные домиков хранятся в Cabin и сюда
    не дублируются. Поле `items` — строго валидируемый список элементов
    {"title", "text"} для секций с несколькими смысловыми элементами
    (тезисы «О пространстве», подписи сцен Hero). Это не конструктор страниц:
    набор ключей фиксирован и совпадает с тем, что реально использует сайт.
    """

    KEYS = (
        'hero',
        'wheel',
        'about',
        'scenarios',
        'services',
        'territory',
        'gallery_heading',
        'faq_heading',
        'booking',
        'catalog',
        'cabin_detail',
        'footer',
        'not_found',
    )
    KEY_CHOICES = [(key, key) for key in KEYS]

    MAX_ITEMS = 20
    ITEM_TITLE_MAX_LENGTH = 200
    ITEM_TEXT_MAX_LENGTH = 1000

    key = models.SlugField(
        max_length=64,
        unique=True,
        verbose_name='Ключ блока',
        help_text='Стабильный системный идентификатор. Доступен только из списка ключей, которые использует сайт.',
    )
    eyebrow = models.CharField(
        max_length=120,
        blank=True,
        verbose_name='Надзаголовок (eyebrow)',
        help_text='Небольшая надпись над заголовком, например «03 / О ПРОСТРАНСТВЕ».',
    )
    title = models.CharField(max_length=200, blank=True, verbose_name='Заголовок')
    title_continuation = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Продолжение заголовка',
        help_text='Дополнительная строка заголовка, если нужна.',
    )
    subtitle = models.CharField(
        max_length=500, blank=True, verbose_name='Подзаголовок'
    )
    body = models.TextField(blank=True, verbose_name='Основной текст')
    cta_label = models.CharField(max_length=120, blank=True, verbose_name='Текст основной ссылки')
    cta_url = models.CharField(
        max_length=255, blank=True, verbose_name='Адрес основной ссылки'
    )
    secondary_cta_label = models.CharField(
        max_length=120, blank=True, verbose_name='Текст дополнительной ссылки'
    )
    secondary_cta_url = models.CharField(
        max_length=255, blank=True, verbose_name='Адрес дополнительной ссылки'
    )
    items = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Структурированные элементы',
        help_text=(
            'Список объектов вида {"title": "…", "text": "…"} — например, тезисы '
            'секции или подписи сцен Hero. Не более 20 элементов.'
        ),
    )

    class Meta(PublishableModel.Meta):
        verbose_name = 'Блок контента страницы'
        verbose_name_plural = 'Контент страниц'

    def __str__(self) -> str:
        return f'{self.key} — {self.title or self.eyebrow or "без заголовка"}'

    def clean(self) -> None:
        errors: dict[str, list[ValidationError]] = {}
        if self.key and self.key not in self.KEYS:
            errors.setdefault('key', []).append(
                ValidationError(
                    'Неизвестный ключ «%(key)s». Доступные ключи: %(keys)s.',
                    params={'key': self.key, 'keys': ', '.join(self.KEYS)},
                )
            )
        items_error = self._validate_items()
        if items_error is not None:
            errors.setdefault('items', []).append(items_error)
        if errors:
            raise ValidationError(errors)

    def _validate_items(self) -> ValidationError | None:
        items = self.items
        if items in (None, ''):
            return None
        if not isinstance(items, list):
            return ValidationError('Структурированные элементы должны быть списком.')
        if len(items) > self.MAX_ITEMS:
            return ValidationError(f'Не более {self.MAX_ITEMS} элементов.')
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                return ValidationError(f'Элемент {index + 1}: ожидается объект {{«title», «text»}}.')
            title = item.get('title')
            if not isinstance(title, str) or not title.strip():
                return ValidationError(f'Элемент {index + 1}: поле «title» обязательно.')
            if len(title) > self.ITEM_TITLE_MAX_LENGTH:
                return ValidationError(
                    f'Элемент {index + 1}: «title» длиннее {self.ITEM_TITLE_MAX_LENGTH} символов.'
                )
            text = item.get('text', '')
            if not isinstance(text, str):
                return ValidationError(f'Элемент {index + 1}: поле «text» должно быть строкой.')
            if len(text) > self.ITEM_TEXT_MAX_LENGTH:
                return ValidationError(
                    f'Элемент {index + 1}: «text» длиннее {self.ITEM_TEXT_MAX_LENGTH} символов.'
                )
        return None


class BookingRequest(models.Model):
    class Status(models.TextChoices):
        NEW = 'new', 'Новая'
        CONTACTED = 'contacted', 'Связались'
        CLOSED = 'closed', 'Закрыта'

    name = models.CharField(max_length=120, verbose_name='Имя')
    phone = models.CharField(max_length=40, verbose_name='Телефон')
    cabin = models.ForeignKey(
        Cabin, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Домик'
    )
    check_in = models.DateField(null=True, blank=True, verbose_name='Заезд')
    check_out = models.DateField(null=True, blank=True, verbose_name='Выезд')
    guests = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(32767)], verbose_name='Количество гостей'
    )
    comment = models.TextField(max_length=2000, blank=True, verbose_name='Комментарий')
    consent = models.BooleanField(verbose_name='Согласие на обработку персональных данных')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Получена')
    status = models.CharField(
        max_length=9, choices=Status.choices, default=Status.NEW, verbose_name='Статус'
    )

    class Meta:
        ordering = ['-created_at', '-id']
        verbose_name = 'Заявка на проживание'
        verbose_name_plural = 'Заявки на проживание'

    def __str__(self) -> str:
        return f'Заявка №{self.pk}'
