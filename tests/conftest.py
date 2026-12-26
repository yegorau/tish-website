import pytest


@pytest.fixture(autouse=True)
def _purge_demo_seed(db):
    """Возвращает тестовую БД к базовой линии, предшествующей миграции 0007.

    Миграция 0007_seed_demo_data наполняет каждую новую базу (включая
    тестовую) демонстрационными записями. Существующие тесты написаны под
    пустую базу, поэтому демозаписи удаляются до каждого теста. Тесты самой
    миграции (tests/test_seed_migration.py) переопределяют эту фикстуру.
    PageContent не трогаем: его начальное наполнение делает миграция 0006,
    и набор тестов уже работает с этим базовым состоянием.
    """
    from tish.models import (
        Amenity,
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

    TerritoryPoint.objects.all().delete()
    StayScenario.objects.all().delete()
    GalleryImage.objects.all().delete()
    FAQItem.objects.all().delete()
    CabinImage.objects.all().delete()
    Service.objects.all().delete()
    Cabin.objects.all().delete()
    CabinType.objects.all().delete()
    Amenity.objects.all().delete()
    SiteSettings.objects.all().delete()


@pytest.fixture
def admin_user(django_user_model):
    return django_user_model.objects.create_superuser(
        username='admin', email='admin@example.com', password='password'
    )


@pytest.fixture
def admin_client(client, admin_user):
    client.force_login(admin_user)
    return client
