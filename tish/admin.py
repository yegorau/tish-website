"""Регистрация моделей «ТИШЬ» в стандартной Django Admin."""

from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db.models import Count, QuerySet
from django.http import HttpRequest, HttpResponseRedirect
from django.urls import reverse
from django.utils.html import format_html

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

admin.site.site_header = 'ТИШЬ — Администрирование'
admin.site.site_title = 'ТИШЬ'
admin.site.index_title = 'Управление сайтом'


def image_preview(image_field, *, height: int = 120) -> str:
    """Безопасное превью загруженного изображения (без mark_safe на пользовательских данных)."""
    name = getattr(image_field, 'name', '') or ''
    if not name:
        return '—'
    try:
        url = image_field.url
    except ValueError:
        return '—'
    return format_html(
        '<img src="{}" alt="" loading="lazy" '
        'style="max-height: {}px; max-width: {}px; object-fit: contain; background: #f0f0f0;" />',
        url,
        height,
        height * 2,
    )


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = '__all__'


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    form = SiteSettingsForm
    fieldsets = [
        (
            'Бренд',
            {
                'fields': ['name', 'slogan', 'description', 'logo', 'logo_preview', 'favicon', 'favicon_preview'],
                'description': 'Логотип и favicon загружаются здесь; подключение в шапке и HTML — этап CMS 3.',
            },
        ),
        (
            'Контакты',
            {'fields': ['phone', 'email', 'address']},
        ),
        (
            'Социальные сети и мессенджеры',
            {'fields': ['telegram', 'whatsapp']},
        ),
        (
            'SEO',
            {'fields': ['meta_title', 'meta_description']},
        ),
        (
            'Отображение секций',
            {
                'fields': [
                    'enable_about',
                    'enable_scenarios',
                    'enable_services',
                    'enable_territory',
                    'enable_gallery',
                    'enable_faq',
                ],
                'description': 'Выключенная секция перестаёт отображаться на сайте.',
            },
        ),
        (
            'Служебное',
            {'fields': ['key', 'created_at', 'updated_at'], 'classes': ['collapse']},
        ),
    ]
    readonly_fields = ['logo_preview', 'favicon_preview', 'created_at', 'updated_at']

    @admin.display(description='Превью логотипа')
    def logo_preview(self, obj: SiteSettings) -> str:
        return image_preview(obj.logo)

    @admin.display(description='Превью favicon')
    def favicon_preview(self, obj: SiteSettings) -> str:
        return image_preview(obj.favicon, height=32)

    def has_add_permission(self, request) -> bool:
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


class PageContentForm(forms.ModelForm):
    class Meta:
        model = PageContent
        fields = '__all__'

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        # Ключ выбирается из фиксированного списка; у существующего блока
        # ключ нельзя сменить — на него завязан сайт.
        self.fields['key'].widget = forms.Select(choices=PageContent.KEY_CHOICES)
        self.fields['key'].help_text = (
            'Стабильный системный идентификатор блока. Новые ключи добавляются '
            'только разработчиком вместе с поддержкой на сайте.'
        )
        if self.instance and self.instance.pk:
            self.fields['key'].disabled = True


@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):
    form = PageContentForm
    list_display = ['key', 'title', 'eyebrow', 'is_published', 'sort_order', 'updated_at']
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published']
    search_fields = ['key', 'title', 'title_continuation', 'eyebrow', 'subtitle', 'body']
    ordering = ['sort_order', 'id']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = [
        (
            'Блок',
            {
                'fields': ['key', 'is_published', 'sort_order'],
                'description': 'Один блок — один экземпляр. Дубли ключей невозможны.',
            },
        ),
        (
            'Заголовки',
            {'fields': ['eyebrow', 'title', 'title_continuation', 'subtitle']},
        ),
        ('Текст', {'fields': ['body']}),
        ('Ссылки (CTA)', {'fields': ['cta_label', 'cta_url', 'secondary_cta_label', 'secondary_cta_url']}),
        (
            'Структурированные элементы',
            {
                'fields': ['items'],
                'description': (
                    'Список объектов вида {"title": "…", "text": "…"} — тезисы секции, '
                    'подписи сцен Hero. Не более 20 элементов. Пустой список — '
                    'если элементы секции не нужны.'
                ),
            },
        ),
        ('Служебное', {'fields': ['created_at', 'updated_at'], 'classes': ['collapse']}),
    ]


class CabinImageInline(admin.TabularInline):
    model = CabinImage
    extra = 0
    autocomplete_fields = ['cabin']
    fields = [
        'asset_key',
        'image',
        'image_preview',
        'category',
        'is_cover',
        'sort_order',
        'alt',
        'file_path',
    ]
    readonly_fields = ['image_preview']

    @admin.display(description='Превью')
    def image_preview(self, obj: CabinImage) -> str:
        return image_preview(obj.image, height=60)


@admin.register(Cabin)
class CabinAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'cabin_type',
        'max_guests',
        'area_sqm',
        'price_from',
        'price_is_demo',
        'bookings_count',
        'is_published',
        'sort_order',
    ]
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published', 'price_is_demo', 'cabin_type', 'amenities']
    search_fields = ['name', 'slug', 'short_description', 'description']
    ordering = ['sort_order', 'id']
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ['amenities']
    inlines = [CabinImageInline]
    fieldsets = [
        (
            'Основное',
            {'fields': ['name', 'slug', 'cabin_type', 'is_published', 'sort_order']},
        ),
        ('Описание', {'fields': ['short_description', 'description']}),
        (
            'Параметры',
            {'fields': ['max_guests', 'area_sqm', 'amenities']},
        ),
        (
            'Цены (демо)',
            {
                'fields': ['price_from', 'price_is_demo'],
                'description': 'Демонстрационные цены. Итоговая стоимость подтверждается ответом на заявку.',
            },
        ),
        ('SEO', {'fields': ['meta_title', 'meta_description'], 'classes': ['collapse']}),
    ]

    def get_queryset(self, request: HttpRequest) -> QuerySet[Cabin]:
        return super().get_queryset(request).annotate(bookings_count=Count('bookingrequest'))

    @admin.display(description='Заявок', ordering='bookings_count')
    def bookings_count(self, obj: Cabin) -> int:
        return obj.bookings_count

    def delete_view(self, request: HttpRequest, object_id, extra_context=None):
        # Единичное удаление домика с заявками: понятное сообщение и рекомендация
        # снять домик с публикации вместо удаления.
        obj = self.get_object(request, object_id)
        if obj is not None and obj.bookingrequest_set.exists():
            self.message_user(
                request,
                f'Домик «{obj.name}» нельзя удалить: с ним связаны заявки. '
                'Снимите домик с публикации — он исчезнет с сайта, заявки сохранятся.',
                messages.WARNING,
            )
            return HttpResponseRedirect(reverse('admin:tish_cabin_change', args=[obj.pk]))
        return super().delete_view(request, object_id, extra_context)

    def delete_queryset(self, request: HttpRequest, queryset: QuerySet[Cabin]) -> None:
        # Массовое удаление через action не может обойти ограничение.
        blocked = queryset.filter(bookingrequest__isnull=False).distinct()
        blocked_count = blocked.count()
        if blocked_count:
            self.message_user(
                request,
                f'{blocked_count} домиков с заявками не удалены. '
                'Снимите их с публикации вместо удаления.',
                messages.WARNING,
            )
        queryset.filter(bookingrequest__isnull=True).delete()


@admin.register(CabinType)
class CabinTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_published', 'sort_order']
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'is_published', 'sort_order']
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published', 'icon']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(CabinImage)
class CabinImageAdmin(admin.ModelAdmin):
    list_display = [
        'asset_key',
        'cabin',
        'image_preview',
        'category',
        'is_cover',
        'sort_order',
        'file_path',
    ]
    list_editable = ['is_cover', 'sort_order']
    list_filter = ['category', 'is_cover', 'cabin']
    search_fields = ['asset_key', 'alt', 'file_path', 'cabin__name']
    autocomplete_fields = ['cabin']
    readonly_fields = ['image_preview']

    @admin.display(description='Превью')
    def image_preview(self, obj: CabinImage) -> str:
        return image_preview(obj.image, height=60)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'price', 'price_type', 'image_preview', 'is_published', 'sort_order']
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published', 'price_type']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ['cabins']
    readonly_fields = ['image_preview']
    fieldsets = [
        ('Основное', {'fields': ['name', 'slug', 'is_published', 'sort_order']}),
        ('Описание', {'fields': ['description']}),
        ('Цена', {'fields': ['price', 'price_type']}),
        ('Медиа', {'fields': ['image', 'image_preview'], 'description': 'Загруженное изображение имеет приоритет над путём ниже.'}),
        ('Медиа (заглушка)', {'fields': ['image_key', 'image_path'], 'classes': ['collapse']}),
        ('Связи', {'fields': ['cabins']}),
    ]

    @admin.display(description='Превью')
    def image_preview(self, obj: Service) -> str:
        return image_preview(obj.image, height=60)


@admin.register(StayScenario)
class StayScenarioAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'image_preview', 'is_published', 'sort_order']
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published']
    search_fields = ['name', 'slug', 'short_description', 'description']
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ['cabins', 'services']
    readonly_fields = ['image_preview']
    fieldsets = [
        ('Основное', {'fields': ['name', 'slug', 'is_published', 'sort_order']}),
        ('Описание', {'fields': ['short_description', 'description']}),
        ('Медиа', {'fields': ['image', 'image_preview'], 'description': 'Загруженное изображение имеет приоритет над путём ниже.'}),
        ('Медиа (заглушка)', {'fields': ['image_key', 'image_path'], 'classes': ['collapse']}),
        ('Связи', {'fields': ['cabins', 'services']}),
    ]

    @admin.display(description='Превью')
    def image_preview(self, obj: StayScenario) -> str:
        return image_preview(obj.image, height=60)


@admin.register(TerritoryPoint)
class TerritoryPointAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'point_type',
        'image_preview',
        'x_percent',
        'y_percent',
        'cabin',
        'service',
        'is_published',
        'sort_order',
    ]
    list_editable = ['is_published', 'sort_order']
    list_filter = ['point_type', 'is_published']
    search_fields = ['name', 'slug', 'short_description']
    ordering = ['sort_order', 'id']
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ['cabin', 'service']
    readonly_fields = ['image_preview']
    fieldsets = [
        (
            'Основное',
            {'fields': ['name', 'slug', 'point_type', 'is_published', 'sort_order']},
        ),
        ('Описание', {'fields': ['short_description']}),
        (
            'Координаты на схеме, %',
            {
                'fields': ['x_percent', 'y_percent'],
                'description': 'Нормализованные координаты схемы территории (0–100 %), независимые от размера экрана.',
            },
        ),
        ('Медиа', {'fields': ['image', 'image_preview'], 'description': 'Загруженное изображение имеет приоритет над медиа из связей и asset_key.'}),
        ('Связи', {'fields': ['cabin', 'service']}),
        ('Медиа (заглушка)', {'fields': ['asset_key'], 'classes': ['collapse']}),
    ]

    @admin.display(description='Превью')
    def image_preview(self, obj: TerritoryPoint) -> str:
        return image_preview(obj.image, height=60)


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'image_key', 'image_preview', 'layout_variant', 'is_published', 'sort_order']
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published', 'layout_variant']
    search_fields = ['title', 'caption', 'image_key', 'alt_text']
    ordering = ['sort_order', 'id']
    readonly_fields = ['image_preview', 'created_at', 'updated_at']
    fieldsets = [
        ('Основное', {'fields': ['title', 'layout_variant', 'is_published', 'sort_order']}),
        ('Подпись', {'fields': ['caption', 'alt_text']}),
        ('Медиа', {'fields': ['image', 'image_preview'], 'description': 'Загруженное изображение имеет приоритет над путём ниже.'}),
        ('Медиа (заглушка)', {'fields': ['image_key', 'image_path'], 'classes': ['collapse']}),
    ]

    @admin.display(description='Превью')
    def image_preview(self, obj: GalleryImage) -> str:
        return image_preview(obj.image, height=60)


@admin.register(FAQItem)
class FAQItemAdmin(admin.ModelAdmin):
    list_display = ['question', 'is_published', 'sort_order']
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published']
    search_fields = ['question', 'answer']


@admin.register(BookingRequest)
class BookingRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at', 'name', 'phone', 'cabin', 'check_in', 'check_out', 'status']
    list_filter = ['status', 'cabin', 'created_at', 'check_in', 'check_out']
    search_fields = ['name', 'phone']
    list_select_related = ['cabin']
    readonly_fields = ['name', 'phone', 'cabin', 'check_in', 'check_out', 'guests', 'comment', 'consent', 'created_at']

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_delete_permission(self, request: HttpRequest, obj=None) -> bool:
        # Заявки содержат персональные данные: удаление — только процедура
        # уполномоченного администратора (суперпользователя).
        return request.user.is_active and request.user.is_superuser

    def delete_queryset(self, request: HttpRequest, queryset: QuerySet[BookingRequest]) -> None:
        if not request.user.is_superuser:
            raise PermissionDenied('Удаление заявок доступно только суперпользователю.')
        super().delete_queryset(request, queryset)
