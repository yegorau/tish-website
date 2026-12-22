"""Регистрация моделей «ТИШЬ» в стандартной Django Admin."""

from django.contrib import admin
from django.http import HttpRequest

from tish.models import (
    Amenity,
    BookingRequest,
    Cabin,
    CabinImage,
    CabinType,
    FAQItem,
    GalleryImage,
    Service,
    SiteSettings,
    StayScenario,
    TerritoryPoint,
)

admin.site.site_header = 'ТИШЬ — Администрирование'
admin.site.site_title = 'ТИШЬ'
admin.site.index_title = 'Управление сайтом'


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = [
        (
            'Бренд',
            {'fields': ['name', 'slogan', 'description']},
        ),
        (
            'Контакты',
            {'fields': ['phone', 'email', 'address', 'telegram', 'whatsapp']},
        ),
        (
            'SEO',
            {'fields': ['meta_title', 'meta_description']},
        ),
        (
            'Модули сайта',
            {
                'fields': [
                    'enable_services',
                    'enable_scenarios',
                    'enable_gallery',
                    'enable_faq',
                ]
            },
        ),
        (
            'Служебное',
            {'fields': ['key'], 'classes': ['collapse']},
        ),
    ]
    readonly_fields = ['created_at', 'updated_at']

    def has_add_permission(self, request) -> bool:
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


class CabinImageInline(admin.TabularInline):
    model = CabinImage
    extra = 0
    fields = ['asset_key', 'category', 'is_cover', 'sort_order', 'alt', 'file_path']


@admin.register(Cabin)
class CabinAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'cabin_type',
        'max_guests',
        'area_sqm',
        'price_from',
        'price_is_demo',
        'is_published',
        'sort_order',
    ]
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


@admin.register(CabinType)
class CabinTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_published', 'sort_order']
    list_filter = ['is_published']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'is_published', 'sort_order']
    list_filter = ['is_published', 'icon']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(CabinImage)
class CabinImageAdmin(admin.ModelAdmin):
    list_display = ['asset_key', 'cabin', 'category', 'is_cover', 'sort_order', 'file_path']
    list_filter = ['category', 'is_cover', 'cabin']
    search_fields = ['asset_key', 'alt', 'file_path', 'cabin__name']


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'price', 'price_type', 'is_published', 'sort_order']
    list_filter = ['is_published', 'price_type']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ['cabins']
    fieldsets = [
        ('Основное', {'fields': ['name', 'slug', 'is_published', 'sort_order']}),
        ('Описание', {'fields': ['description']}),
        ('Цена', {'fields': ['price', 'price_type']}),
        ('Медиа (заглушка)', {'fields': ['image_key', 'image_path'], 'classes': ['collapse']}),
        ('Связи', {'fields': ['cabins']}),
    ]


@admin.register(StayScenario)
class StayScenarioAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_published', 'sort_order']
    list_filter = ['is_published']
    search_fields = ['name', 'slug', 'short_description', 'description']
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ['cabins', 'services']
    fieldsets = [
        ('Основное', {'fields': ['name', 'slug', 'is_published', 'sort_order']}),
        ('Описание', {'fields': ['short_description', 'description']}),
        ('Медиа (заглушка)', {'fields': ['image_key', 'image_path'], 'classes': ['collapse']}),
        ('Связи', {'fields': ['cabins', 'services']}),
    ]


@admin.register(TerritoryPoint)
class TerritoryPointAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'point_type',
        'x_percent',
        'y_percent',
        'cabin',
        'service',
        'is_published',
        'sort_order',
    ]
    list_filter = ['point_type', 'is_published']
    search_fields = ['name', 'slug', 'short_description']
    ordering = ['sort_order', 'id']
    prepopulated_fields = {'slug': ('name',)}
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
        ('Связи', {'fields': ['cabin', 'service']}),
        ('Медиа (заглушка)', {'fields': ['asset_key'], 'classes': ['collapse']}),
    ]


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'image_key', 'layout_variant', 'is_published', 'sort_order']
    list_editable = ['is_published', 'sort_order']
    list_filter = ['is_published', 'layout_variant']
    search_fields = ['title', 'caption', 'image_key', 'alt_text']
    ordering = ['sort_order', 'id']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(FAQItem)
class FAQItemAdmin(admin.ModelAdmin):
    list_display = ['question', 'is_published', 'sort_order']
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
