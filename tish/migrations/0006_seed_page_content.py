"""Начальное наполнение PageContent демонстрационными текстами (CMS 2).

Идемпотентно: get_or_create по ключу. Существующие записи — в том числе
отредактированные владельцем — никогда не перезаписываются, дубликаты
не создаются.
"""

from django.db import migrations

from tish.demo_data import PAGE_CONTENT


def seed_page_content(apps, schema_editor):
    page_content = apps.get_model('tish', 'PageContent')
    for item in PAGE_CONTENT:
        page_content.objects.get_or_create(key=item['key'], defaults=item)


def noop(apps, schema_editor):
    # Обратная миграция ничего не удаляет: контент мог быть отредактирован.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('tish', '0005_pagecontent_cabinimage_image_galleryimage_image_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_page_content, noop),
    ]
