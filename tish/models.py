"""Доменные модели глэмпинга «ТИШЬ».

Источник требований — SPEC.md §8. Реальные изображения пока не поставляются:
медиа-модели хранят только метаданные и зарезервированные пути из ASSET_MANIFEST.md.
"""

from django.core.exceptions import ValidationError
from django.db import models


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
    enable_services = models.BooleanField(default=True, verbose_name='Показывать услуги')
    enable_scenarios = models.BooleanField(default=True, verbose_name='Показывать сценарии')
    enable_gallery = models.BooleanField(default=True, verbose_name='Показывать галерею')
    enable_faq = models.BooleanField(default=True, verbose_name='Показывать FAQ')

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
    image_key = models.SlugField(max_length=80, blank=True, verbose_name='Ключ ассета')
    image_path = models.CharField(max_length=255, blank=True, verbose_name='Путь к изображению')

    class Meta(PublishableModel.Meta):
        verbose_name = 'Сценарий отдыха'
        verbose_name_plural = 'Сценарии отдыха'

    def __str__(self) -> str:
        return self.name


class FAQItem(PublishableModel):
    """Вопрос из раздела FAQ / правил."""

    question = models.CharField(max_length=255, verbose_name='Вопрос')
    answer = models.TextField(verbose_name='Ответ')

    class Meta(PublishableModel.Meta):
        verbose_name = 'Вопрос FAQ'
        verbose_name_plural = 'FAQ'

    def __str__(self) -> str:
        return self.question
