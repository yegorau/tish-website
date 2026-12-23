"""Демонстрационные данные «ТИШЬ» (SPEC §2).

Названия и slug домиков — из SPEC.md. Цены — тестовые (Cabin.price_is_demo=True).
Идемпотентность: повторный запуск обновляет существующие записи по естественным
ключам (slug / asset_key / key) и не создаёт дубликаты.
"""

ABOUT_PHOTO = '/static/images/about/about-architecture-main.png'
CAMPFIRE_KEY = 'atmosphere-campfire'
CAMPFIRE_PHOTO = f'/static/images/atmosphere/{CAMPFIRE_KEY}.png'
INTERIOR_PHOTO = '/static/images/gallery/gallery-interior-panorama.png'
FOREST_PHOTO = '/static/images/hero/hero-scene-02-forest.webp'
LAKE_PHOTO = '/static/images/hero/hero-scene-03-lake.webp'

SERVICE_PHOTOS = {
    'banya': ('service-banya', '/static/images/services/service-banya.png'),
    'chan': ('service-chan', '/static/images/services/service-chan.png'),
    'breakfast': ('service-breakfast', '/static/images/services/service-breakfast.png'),
    'rental': ('service-rental', '/static/images/services/service-rental.png'),
    'campfire-set': ('service-campfire-set', CAMPFIRE_PHOTO),
    'late-checkout': ('service-late-checkout', INTERIOR_PHOTO),
}

LEGACY_SERVICE_PLACEHOLDERS = {
    'banya': ('spa-cover', 'media/assets/services/spa-cover.webp'),
    'breakfast': ('service-breakfast', 'media/assets/services/breakfast.webp'),
    'rental': ('service-rental', 'media/assets/services/rental.webp'),
}

SCENARIO_COVER_CABINS = {
    'for-two': ('scenario-for-two', 'lake-house'),
    'family-weekend': ('scenario-family', 'family-lodge'),
}

SCENARIO_PHOTOS = {
    'company': ('scenario-company', CAMPFIRE_PHOTO),
    'quiet-day': ('scenario-quiet-day', FOREST_PHOTO),
}

# Фотографии точек территории: asset_key точки → публичный путь.
# Используются сериализатором TerritoryPointData (домики и баня берут фото из связей).
TERRITORY_PHOTOS = {
    CAMPFIRE_KEY: CAMPFIRE_PHOTO,
    'territory-parking': '/static/images/territory/territory-parking.webp',
    'territory-pier': '/static/images/territory/territory-pier.webp',
}

GALLERY_IMAGES = [
    {
        'image_key': 'gallery-architecture',
                'image_path': ABOUT_PHOTO,
        'title': 'Дом среди сосен',
        'caption': 'Дом стоит на опушке, в нескольких шагах от леса.',
        'alt_text': 'Архитектурный дом на опушке соснового леса',
        'layout_variant': 'wide',
    },
    {
        'image_key': 'gallery-interior',
                'image_path': INTERIOR_PHOTO,
        'title': 'Свет внутри',
        'caption': 'Утренний свет ложится на деревянные стены.',
        'alt_text': 'Деревянный интерьер домика с панорамным окном',
        'layout_variant': 'portrait',
    },
    {
        'image_key': 'gallery-forest',
                'image_path': FOREST_PHOTO,
        'title': 'Тропа к воде',
        'caption': 'По тропе между соснами можно выйти к берегу.',
        'alt_text': 'Узкая тропа между соснами по дороге к озеру',
        'layout_variant': 'portrait',
    },
    {
        'image_key': 'gallery-lake',
                'image_path': LAKE_PHOTO,
        'title': 'Озеро на рассвете',
        'caption': 'Утром над водой ещё держится туман.',
        'alt_text': 'Лесное озеро в утреннем тумане',
        'layout_variant': 'wide',
    },
    {
        'image_key': 'gallery-evening',
                'image_path': '/static/images/gallery/gallery-evening-aframe.png',
        'title': 'Когда зажигаются окна',
        'caption': 'К вечеру терраса освещается тёплым светом из дома.',
        'alt_text': 'Домик и терраса в тёплом вечернем свете',
        'layout_variant': 'standard',
    },
]


CABINS = [
    {
        'slug': 'a-frame',
        'name': 'А-фрейм',
        'max_guests': 2,
        'area_sqm': 32,
        'price_from': '7500.00',
        'short_description': 'Треугольный дом с панорамным окном во всю стену.',
        'description': (
            'Двухэтажный дом треугольной формы. На первом этаже — кухня и lounge-зона, '
            'на втором — спальня с видом на лес. Печь, терраса, отдельная парковка.'
        ),
        'amenities': ['wifi', 'view', 'fire', 'shower', 'kitchen', 'terrace', 'parking'],
    },
    {
        'slug': 'barnhouse',
        'name': 'Барнхаус',
        'max_guests': 4,
        'area_sqm': 48,
        'price_from': '9800.00',
        'short_description': 'Светлый дом в стиле амбар с двумя спальнями.',
        'description': (
            'Просторный дом с высокими потолками и большими окнами. Две спальни, '
            'кухня-гостиная, терраса с мангалом. Подходит для семьи или пары пар.'
        ),
        'amenities': ['wifi', 'view', 'fire', 'shower', 'kitchen', 'bbq', 'terrace', 'parking'],
    },
    {
        'slug': 'panorama',
        'name': 'Панорама',
        'max_guests': 2,
        'area_sqm': 36,
        'price_from': '8900.00',
        'short_description': 'Дом со стеклянным фасадом на опушке.',
        'description': (
            'Фасад из панорамного остекления: лес за стеклом из любой точки дома. '
            'Кровать у окна, дровяная печь, терраса с видом на озеро.'
        ),
        'amenities': ['wifi', 'view', 'fire', 'shower', 'kitchen', 'terrace', 'parking'],
    },
    {
        'slug': 'family-lodge',
        'name': 'Семейный лодж',
        'max_guests': 6,
        'area_sqm': 72,
        'price_from': '14500.00',
        'short_description': 'Большой лодж для семьи или компании до шести гостей.',
        'description': (
            'Три спальни, кухня-гостиная с камином и обеденным столом на восемь персон. '
            'Своя зона барбекю и места для двух машин.'
        ),
        'amenities': [
            'wifi', 'view', 'fire', 'shower', 'kitchen', 'bbq', 'terrace', 'parking',
            'conditioner',
        ],
    },
    {
        'slug': 'forest-cube',
        'name': 'Лесной куб',
        'max_guests': 2,
        'area_sqm': 28,
        'price_from': '6900.00',
        'short_description': 'Компактный дом-куб в глубине леса.',
        'description': (
            'Минималистичный куб среди сосен. Всё необходимое в компактной планировке: '
            'спальня, мини-кухня, душ. Терраса на крыше.'
        ),
        'amenities': ['wifi', 'view', 'shower', 'kitchen', 'terrace', 'parking'],
    },
    {
        'slug': 'lake-house',
        'name': 'Дом у воды',
        'max_guests': 4,
        'area_sqm': 54,
        'price_from': '12500.00',
        'short_description': 'Дом на берегу озера с собственным причалом.',
        'description': (
            'Две спальни, гостиная с панорамным окном на воду и терраса у причала. '
            'На терратуаре — костровая чаша. Сапы и лодка по записи.'
        ),
        'amenities': [
            'wifi', 'view', 'fire', 'shower', 'kitchen', 'bbq', 'terrace', 'parking',
            'campfire',
        ],
    },
]

AMENITIES = [
    {'slug': 'wifi', 'name': 'Wi-Fi', 'icon': 'wifi'},
    {'slug': 'view', 'name': 'Панорамные окна', 'icon': 'view'},
    {'slug': 'fire', 'name': 'Печь / камин', 'icon': 'fire'},
    {'slug': 'shower', 'name': 'Душ', 'icon': 'shower'},
    {'slug': 'kitchen', 'name': 'Кухня', 'icon': 'kitchen'},
    {'slug': 'bbq', 'name': 'Мангал и барбекю', 'icon': 'bbq'},
    {'slug': 'parking', 'name': 'Парковка', 'icon': 'parking'},
    {'slug': 'conditioner', 'name': 'Кондиционер', 'icon': 'conditioner'},
    {'slug': 'terrace', 'name': 'Терраса', 'icon': 'terrace'},
    {'slug': 'campfire', 'name': 'Костровая зона', 'icon': 'firewood'},
]

SERVICES = [
    {
        'slug': 'banya',
        'name': 'Баня',
        'description': 'Уличная баня на дровах, веник и чай включены. Запись за сутки.',
        'price': '3500.00',
        'price_type': 'fixed',

    },
    {
        'slug': 'chan',
        'name': 'Купель-чан',
        'description': 'Купель с подогревом на дровах, работает круглый год.',
        'price': '2500.00',
        'price_type': 'per_hour',
    },
    {
        'slug': 'breakfast',
        'name': 'Завтрак у домика',
        'description': 'Корзина с завтраком к назначенному часу: каша, яйца, выпечка, кофе.',
        'price': '900.00',
        'price_type': 'per_person',

    },
    {
        'slug': 'rental',
        'name': 'Аренда инвентаря',
        'description': 'Велосипеды, сапы, лыжи и снегоступы в зависимости от сезона.',
        'price': '500.00',
        'price_type': 'per_hour',
        'image_key': 'service-rental',

    },
    {
        'slug': 'campfire-set',
        'name': 'Костровый набор',
        'description': 'Дрова, розжиг, маршмеллоу и гриль-решётка. Костровая чаша у домика.',
        'price': '1200.00',
        'price_type': 'fixed',
    },
    {
        'slug': 'late-checkout',
        'name': 'Поздний выезд',
        'description': 'Остаётесь дольше при отсутствии брони на следующие сутки.',
        'price': '1000.00',
        'price_type': 'per_hour',
    },
]

SCENARIOS = [
    {
        'slug': 'for-two',
        'name': 'Вдвоём у озера',
        'short_description': 'Тихий уикенд для двоих: панорамные окна, чан и завтрак.',
        'description': 'Маршрут на два дня: заезд, вечер в чане, завтрак у воды и прогулка по лесной тропе.',
        'cabins': ['a-frame', 'panorama', 'forest-cube'],
        'services': ['chan', 'breakfast'],
    },
    {
        'slug': 'family-weekend',
        'name': 'Семейный уикенд',
        'short_description': 'Большой дом, завтраки в корзине и инвентарь для всех.',
        'description': 'Просторные дома для семьи, аренда велосипедов и сапов, баня на вечер.',
        'cabins': ['family-lodge', 'barnhouse', 'lake-house'],
        'services': ['breakfast', 'rental'],
    },
    {
        'slug': 'company',
        'name': 'Компания у костра',
        'short_description': 'Дома рядом, общая костровая зона и баня на всех.',
        'description': 'Бронируйте соседние дома, вечером — костровая чаша и баня по записи.',
        'cabins': ['barnhouse', 'family-lodge', 'lake-house'],
        'services': ['campfire-set', 'banya'],
    },
    {
        'slug': 'quiet-day',
        'name': 'Тихий выходной',
        'short_description': 'Один день без планов: лес, книга, чан и ранний завтрак.',
        'description': 'Для тех, кто приезжает перезагрузиться: компактный дом, минимум услуг, максимум тишины.',
        'cabins': ['forest-cube', 'a-frame'],
        'services': ['breakfast', 'chan'],
    },
]

FAQ = [
    {
        'question': 'Во сколько заезд и выезд?',
        'answer': 'Заезд с 15:00, выезд до 12:00. Ранний заезд и поздний выезд — по согласованию и при наличии возможности.',
    },
    {
        'question': 'Можно ли с детьми?',
        'answer': 'Да, дети любого возраста. В «Семейном лодже» и «Барнхаусе» есть место для детской кроватки — сообщите заранее.',
    },
    {
        'question': 'Можно ли с животными?',
        'answer': 'Небольших питомцев принимаем по предварительному согласованию. В каждом доме — плед и миска.',
    },
    {
        'question': 'Как работает отмена?',
        'answer': 'Бесплатная отмена за 7 дней до заезда. Позже удерживается стоимость первых суток. Точные условия подтверждаем при ответе на заявку.',
    },
    {
        'question': 'Есть ли парковка?',
        'answer': 'У каждого домика — своё парковочное место, у «Семейного лоджа» — два.',
    },
    {
        'question': 'Есть ли кухня?',
        'answer': 'В каждом доме — мини-кухня с плитой, холодильником и посудой. Мангальная зона — на террасе или у домика.',
    },
    {
        'question': 'Соблюдается ли тишина?',
        'answer': 'После 23:00 — тихие часы. Громкая музыка и шумные компании за пределами своей террасы не приветствуются.',
    },
    {
        'question': 'Можно ли разводить костёр?',
        'answer': 'Только в костровых чашах. Костровый набор с дровами можно заказать как дополнительную услугу.',
    },
]

# Точки схематичной карты территории (этап 6.1).
# Координаты — условные проценты схемы (0–100), не привязанные к экрану.
# Домики связываются с Cabin по slug; баня — с опубликованной услугой `banya`.
TERRITORY_POINTS = [
    {
        'slug': 'a-frame',
        'name': 'А-фрейм',
        'point_type': 'cabin',
        'short_description': 'Треугольный дом с панорамным окном на лес.',
        'x_percent': '18.00',
        'y_percent': '30.00',
        'cabin': 'a-frame',
    },
    {
        'slug': 'barnhouse',
        'name': 'Барнхаус',
        'point_type': 'cabin',
        'short_description': 'Светлый дом в стиле амбар, две спальни.',
        'x_percent': '35.00',
        'y_percent': '18.00',
        'cabin': 'barnhouse',
    },
    {
        'slug': 'panorama',
        'name': 'Панорама',
        'point_type': 'cabin',
        'short_description': 'Стеклянный фасад на опушке, вид на озеро.',
        'x_percent': '50.00',
        'y_percent': '40.00',
        'cabin': 'panorama',
    },
    {
        'slug': 'family-lodge',
        'name': 'Семейный лодж',
        'point_type': 'cabin',
        'short_description': 'Большой лодж для семьи или компании.',
        'x_percent': '32.00',
        'y_percent': '58.00',
        'cabin': 'family-lodge',
    },
    {
        'slug': 'forest-cube',
        'name': 'Лесной куб',
        'point_type': 'cabin',
        'short_description': 'Компактный дом-куб в глубине леса.',
        'x_percent': '12.00',
        'y_percent': '52.00',
        'cabin': 'forest-cube',
    },
    {
        'slug': 'lake-house',
        'name': 'Дом у воды',
        'point_type': 'cabin',
        'short_description': 'Дом на берегу озера с собственным причалом.',
        'x_percent': '68.00',
        'y_percent': '68.00',
        'cabin': 'lake-house',
    },
    {
        'slug': 'sauna',
        'name': 'Баня',
        'point_type': 'sauna',
        'short_description': 'Уличная баня на дровах, веник и чай включены.',
        'x_percent': '55.00',
        'y_percent': '60.00',
        'service': 'banya',
    },
    {
        'slug': 'campfire',
        'name': 'Костровая зона',
        'point_type': 'campfire',
        'short_description': 'Общая костровая чаша между домами.',
        'x_percent': '44.00',
        'y_percent': '76.00',
        'asset_key': CAMPFIRE_KEY,
    },
    {
        'slug': 'parking',
        'name': 'Парковка',
        'point_type': 'parking',
        'short_description': 'Гостевая парковка у входа на территорию.',
        'x_percent': '6.00',
        'y_percent': '84.00',
        'asset_key': 'territory-parking',
    },
    {
        'slug': 'pier',
        'name': 'Причал',
        'point_type': 'pier',
        'short_description': 'Деревянный причал на озере, сапы по записи.',
        'x_percent': '82.00',
        'y_percent': '86.00',
        'asset_key': 'territory-pier',
    },
]

SITE_SETTINGS = {
    'name': 'ТИШЬ',
    'slogan': 'Архитектура тишины у леса и озера',
    'description': 'Небольшое пространство отдельных архитектурных домов рядом с лесом и озером.',
    'phone': '+7 (900) 000-00-00',
    'email': 'hello@tish.example',
    'address': 'Ленинградская область, демонстрационная локация',
    'telegram': '@tish_demo',
    'whatsapp': '+7 (900) 000-00-00',
    'meta_title': 'ТИШЬ — глэмпинг в Ленинградской области',
    'meta_description': 'Отдельные архитектурные дома у леса и озера: А-фрейм, Барнхаус, Панорама. Демонстрационный сайт.',
}

# Начальное наполнение PageContent (этап CMS 2): тексты соответствуют фактическим
# текущим текстам Vue-компонентов. Применяется только через get_or_create —
# правки владельца никогда не перезаписываются.
PAGE_CONTENT = [
    {
        'key': 'hero',
        'eyebrow': 'Архитектура тишины — 01',
        'title': 'ТИШЬ',
        'subtitle': 'Архитектурные дома среди леса и воды',
        'cta_label': 'Выбрать домик',
        'cta_url': '#cabins',
        'secondary_cta_label': 'Смотреть территорию',
        'secondary_cta_url': '#territory',
        'items': [
            {'title': 'Ближе к природе.', 'text': ''},
            {'title': 'Исчезнуть из шума.', 'text': 'Остаться в тишине.'},
        ],
        'sort_order': 0,
    },
    {
        'key': 'wheel',
        'eyebrow': '+ Выбор пространства',
        'title': 'Домики, в которых',
        'title_continuation': 'слышно себя.',
        'sort_order': 10,
    },
    {
        'key': 'about',
        'eyebrow': '03 / О ПРОСТРАНСТВЕ',
        'title': 'Ближе к природе.',
        'title_continuation': 'Дальше от лишнего.',
        'subtitle': 'Отдельные дома, панорамные окна, приватные террасы и маршруты к воде. Всё, чтобы переключиться с городского темпа на свой.',
        'body': 'ТИШЬ — пространство архитектурных домов среди хвойного леса. Здесь нет случайных деталей: только продуманная архитектура, собственный ритм и природа, которая становится частью каждого дня.',
        'items': [
            {'title': 'Архитектурные дома', 'text': ''},
            {'title': 'Приватная территория', 'text': ''},
            {'title': 'Лес и озеро', 'text': ''},
        ],
        'sort_order': 30,
    },
    {
        'key': 'scenarios',
        'eyebrow': '04 / СЦЕНАРИИ ОТДЫХА',
        'title': 'У каждого — свой способ отдыхать.',
        'sort_order': 40,
    },
    {
        'key': 'services',
        'eyebrow': '05 / ДОПОЛНИТЕЛЬНЫЕ УСЛУГИ',
        'title': 'Отдых состоит из деталей.',
        'subtitle': 'Баня, горячий чан, завтраки и всё, что делает время за городом особенным.',
        'sort_order': 50,
    },
    {
        'key': 'territory',
        'eyebrow': '06 / ТЕРРИТОРИЯ',
        'title': 'Место, где можно замедлиться.',
        'subtitle': 'Шесть архитектурных домов среди леса. Тропинки к воде, баня и пространства для отдыха — всё на одной территории.',
        'sort_order': 60,
    },
    {
        'key': 'gallery_heading',
        'eyebrow': '07 / ГАЛЕРЕЯ',
        'title': 'Моменты, которые остаются.',
        'sort_order': 70,
    },
    {
        'key': 'faq_heading',
        'eyebrow': '08 / ВОПРОСЫ И ОТВЕТЫ',
        'title': 'Прежде чем оказаться в тишине.',
        'sort_order': 80,
    },
    {
        'key': 'booking',
        'eyebrow': '09 / НАЧАЛО ОТДЫХА',
        'title': 'Время, которое принадлежит вам.',
        'body': 'Выберите подходящий домик и оставьте заявку. Мы поможем организовать отдых, в котором не нужно никуда торопиться.',
        'sort_order': 90,
    },
    {
        'key': 'catalog',
        'eyebrow': 'Каталог размещений',
        'title': 'Найдите свой',
        'title_continuation': 'медленный день.',
        'body': 'Архитектурные дома в лесу у озера. Пространства с собственным характером, чтобы выбрать подходящий ритм отдыха.',
        'sort_order': 100,
    },
    {
        'key': 'cabin_detail',
        'title': 'Пространство',
        'title_continuation': 'для себя.',
        'body': 'Мы свяжемся, уточним детали и поможем выбрать подходящий домик. Заявка не подтверждает бронирование.',
        'cta_label': 'Оставить заявку',
        'cta_url': '#inquiry',
        'sort_order': 110,
    },
    {
        'key': 'footer',
        'title': 'ТИШЬ',
        'subtitle': 'Архитектурные дома у леса и озера',
        'body': 'Ленинградская область',
        'sort_order': 120,
    },
    {
        'key': 'not_found',
        'title': 'Страница',
        'title_continuation': 'не найдена.',
        'body': 'Страница не найдена или больше не опубликована.',
        'cta_label': 'Вернуться в каталог',
        'cta_url': '/cabins/',
        'secondary_cta_label': 'На главную',
        'secondary_cta_url': '/',
        'sort_order': 130,
    },
]

CABIN_IMAGES = [
    {
        'cabin': 'a-frame',
        'asset_key': 'cabin-a-frame-cover',
        'file_path': '/static/images/cabins/cabin-a-frame-cover.png',
        'alt': 'Экстерьер домика «А-фрейм»',
        'category': 'exterior',
        'is_cover': True,
    },
    {
        'cabin': 'a-frame',
        'asset_key': 'cabin-a-frame-interior',
        'file_path': 'media/assets/cabins/a-frame/interior-01.webp',
        'alt': 'Интерьер домика с панорамным окном',
        'category': 'interior',
        'is_cover': False,
    },
    {
        'cabin': 'barnhouse',
        'asset_key': 'cabin-barnhouse-cover',
        'file_path': '/static/images/cabins/cabin-barnhouse-cover.png',
        'alt': 'Экстерьер домика «Барнхаус»',
        'category': 'exterior',
        'is_cover': True,
    },
    {
        'cabin': 'panorama',
        'asset_key': 'cabin-panorama-cover',
        'file_path': '/static/images/cabins/cabin-panorama-cover.png',
        'alt': 'Экстерьер домика «Панорама»',
        'category': 'exterior',
        'is_cover': True,
    },
    {
        'cabin': 'family-lodge',
        'asset_key': 'cabin-family-lodge-cover',
        'file_path': '/static/images/cabins/cabin-family-lodge-cover.png',
        'alt': 'Экстерьер домика «Семейный лодж»',
        'category': 'exterior',
        'is_cover': True,
    },
    {
        'cabin': 'forest-cube',
        'asset_key': 'cabin-forest-cube-cover',
        'file_path': '/static/images/cabins/cabin-forest-cube-cover.png',
        'alt': 'Экстерьер домика «Лесной куб»',
        'category': 'exterior',
        'is_cover': True,
    },
    {
        'cabin': 'lake-house',
        'asset_key': 'cabin-lake-house-cover',
        'file_path': '/static/images/cabins/cabin-lake-house-cover.png',
        'alt': 'Экстерьер домика «Дом у воды»',
        'category': 'exterior',
        'is_cover': True,
    },
]

PHOTO_ALTS = {
    **{item['file_path']: item['alt'] for item in CABIN_IMAGES if item['is_cover']},
    **{item['image_path']: item['alt_text'] for item in GALLERY_IMAGES},
    CAMPFIRE_PHOTO: 'Горящий костёр в зоне отдыха среди сосен',
    TERRITORY_PHOTOS['territory-parking']: 'Гостевая парковка у входа на территорию',
    TERRITORY_PHOTOS['territory-pier']: 'Деревянный причал на озере',
    SERVICE_PHOTOS['banya'][1]: 'Дровяная баня на территории глэмпинга',
    SERVICE_PHOTOS['chan'][1]: 'Уличная купель-чан',
    SERVICE_PHOTOS['breakfast'][1]: 'Завтрак у домика',
    SERVICE_PHOTOS['rental'][1]: 'Прокатный инвентарь',
}
