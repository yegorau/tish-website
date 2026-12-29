<script setup lang="ts">
import { computed, ref } from 'vue';
import { Link } from '@inertiajs/vue3';
import { cmsText, useCms } from '../../composables/use-cms';
import SiteHead from '../../components/layout/site-head.vue';
import type { PageContent } from '../../types/cms';
import SiteFooter from '../../components/layout/site-footer.vue';
import SiteHeader from '../../components/layout/site-header.vue';
import UiContainer from '../../components/ui/ui-container.vue';
import UiArrow from '../../components/ui/ui-arrow.vue';
import CabinPhoto from '../../components/cabins/cabin-photo.vue';
import CabinWheel from '../../components/cabins/cabin-wheel.vue';
import type { CabinCardData } from '../../types/cabins';

type SortKey = 'price' | 'guests' | 'default';

const props = defineProps<{ cabins: CabinCardData[]; page_content: PageContent }>();
const { brand } = useCms();
const block = computed(() => props.page_content.catalog);
const guestFilter = ref('all');
const typeFilter = ref('all');
const amenityFilter = ref('all');
const sortBy = ref<SortKey>('default');

const types = computed(() => [...new Map(props.cabins.map((cabin) => [cabin.cabin_type.slug, cabin.cabin_type])).values()]);
const amenities = computed(() => [...new Map(props.cabins.flatMap((cabin) => cabin.amenities).map((amenity) => [amenity.slug, amenity])).values()]);
const filteredCabins = computed(() => {
  const result = props.cabins.filter((cabin) => {
    const matchesGuests = guestFilter.value === 'all' || cabin.max_guests >= Number(guestFilter.value);
    const matchesType = typeFilter.value === 'all' || cabin.cabin_type.slug === typeFilter.value;
    const matchesAmenity = amenityFilter.value === 'all' || cabin.amenities.some((amenity) => amenity.slug === amenityFilter.value);
    return matchesGuests && matchesType && matchesAmenity;
  });
  return [...result].sort((a, b) => {
    if (sortBy.value === 'guests') return b.max_guests - a.max_guests;
    if (sortBy.value === 'price') {
      if (a.price_from === null) return b.price_from === null ? 0 : 1;
      if (b.price_from === null) return -1;
      return Number(a.price_from) - Number(b.price_from);
    }
    return 0;
  });
});

function formatPrice(price: string | null) {
  return price ? `от ${new Intl.NumberFormat('ru-RU').format(Number(price))} ₽` : 'Цена по запросу';
}
</script>

<template>
  <SiteHead />
  <SiteHeader :links="[{ href: '/', label: 'Главная' }, { href: '#catalog', label: 'Каталог' }]" />
  <main id="content">
    <section class="catalog-hero">
      <UiContainer>
        <p class="catalog-kicker"><span aria-hidden="true">04</span> {{ cmsText(block?.eyebrow, 'Каталог размещений') }}</p>
        <div class="catalog-heading"><h1 class="[overflow-wrap:anywhere]">{{ cmsText(block?.title, 'Найдите свой') }}<br /><em>{{ cmsText(block?.title_continuation, 'медленный день.') }}</em></h1><p>{{ cmsText(block?.body) || cmsText(block?.subtitle, 'Архитектурные дома в лесу у озера. Пространства с собственным характером, чтобы выбрать подходящий ритм отдыха.') }}</p></div>
      </UiContainer>
    </section>
    <CabinWheel :cabins="cabins" />
    <section id="catalog" class="catalog-list">
      <UiContainer>
        <div v-reveal class="catalog-list__top"><div><p class="catalog-kicker"><span aria-hidden="true">+</span> Все домики</p><h2>Выберите пространство</h2></div><p class="catalog-list__count">{{ filteredCabins.length }} из {{ cabins.length }}</p></div>
        <form class="catalog-filters" aria-label="Фильтры каталога" @submit.prevent>
          <label><span id="filter-guests">{{ cmsText(block?.items[0]?.title, 'Гости') }}</span><select v-model="guestFilter" aria-labelledby="filter-guests"><option value="all">Любое количество</option><option value="2">От 2 гостей</option><option value="4">От 4 гостей</option><option value="6">От 6 гостей</option></select></label>
          <label><span id="filter-type">{{ cmsText(block?.items[1]?.title, 'Тип размещения') }}</span><select v-model="typeFilter" aria-labelledby="filter-type"><option value="all">Все типы</option><option v-for="type in types" :key="type.slug" :value="type.slug">{{ type.name }}</option></select></label>
          <label><span id="filter-amenities">{{ cmsText(block?.items[2]?.title, 'Удобства') }}</span><select v-model="amenityFilter" aria-labelledby="filter-amenities"><option value="all">Любые удобства</option><option v-for="amenity in amenities" :key="amenity.slug" :value="amenity.slug">{{ amenity.name }}</option></select></label>
          <label><span id="filter-sort">{{ cmsText(block?.items[3]?.title, 'Сортировка') }}</span><select v-model="sortBy" aria-labelledby="filter-sort"><option value="default">По порядку</option><option value="price">Сначала дешевле</option><option value="guests">По вместимости</option></select></label>
        </form>
        <div v-if="filteredCabins.length" class="catalog-grid">
          <article v-for="cabin in filteredCabins" :key="cabin.slug" v-reveal class="cabin-card">
            <Link class="cabin-card__media" :href="cabin.url" :aria-label="`Подробнее о домике «${cabin.name}»`">
              <CabinPhoto :file-path="cabin.cover?.file_path" :alt="cabin.cover?.alt || cabin.name">
                <span>{{ cabin.cover?.asset_key || `cabin-${cabin.slug}-cover` }}</span>
              </CabinPhoto>
              <b aria-hidden="true"><UiArrow size="1.4rem" /></b>
            </Link>
            <div class="cabin-card__body"><div class="cabin-card__meta"><span>{{ cabin.cabin_type.name }}</span><span>{{ brand }} / {{ cabin.max_guests }}</span></div><h3><Link :href="cabin.url">{{ cabin.name }}</Link></h3><p>{{ cabin.short_description }}</p><dl><div><dt>Гостей</dt><dd>до {{ cabin.max_guests }}</dd></div><div><dt>Площадь</dt><dd>{{ cabin.area_sqm ? `${cabin.area_sqm} м²` : '—' }}</dd></div></dl><ul><li v-for="amenity in cabin.amenities.slice(0, 3)" :key="amenity.slug">{{ amenity.name }}</li></ul><div class="cabin-card__price"><span>{{ formatPrice(cabin.price_from) }}</span><small v-if="cabin.price_is_demo">цена демо</small></div></div>
          </article>
        </div>
        <div v-else class="catalog-empty"><strong>Ничего не найдено</strong><p>Измените параметры фильтра, чтобы увидеть другие варианты.</p></div>
      </UiContainer>
    </section>
  </main>
  <SiteFooter />
</template>

<style scoped>
.catalog-hero { padding-block: clamp(6rem, 14vw, 12rem) clamp(4rem, 9vw, 8rem); border-block-end: 1px solid var(--color-border); }
.catalog-kicker { margin: 0 0 var(--space-6); color: var(--color-forest); font-size: .75rem; letter-spacing: .08em; }
.catalog-kicker span { margin-right: .7rem; }
.catalog-heading { display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(16rem, .7fr); gap: var(--space-8); align-items: end; }
h1, h2 { margin: 0; letter-spacing: -.085em; line-height: .92; font-weight: 500; }
h1 { font-size: clamp(3.2rem, 8vw, 8rem); } h1 em { color: var(--color-muted); font-style: normal; }
.catalog-heading > p { max-width: 28ch; margin: 0; color: var(--color-muted); font-size: .9rem; line-height: 1.8; }
.catalog-list { padding-block: clamp(5rem, 10vw, 9rem); border-block-start: 1px solid var(--color-border); }
.catalog-list__top { display: flex; justify-content: space-between; align-items: end; gap: 2rem; margin-bottom: 3rem; } h2 { font-size: clamp(2.2rem, 5vw, 5rem); }
.catalog-list__count { margin: 0; color: var(--color-muted); font-size: .75rem; }
.catalog-filters { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; padding-block: 1.2rem; border-block: 1px solid var(--color-border); }
.catalog-filters label { display: grid; gap: .5rem; color: var(--color-muted); font-size: .68rem; letter-spacing: .06em; }
select { width: 100%; min-height: 2.8rem; padding: .5rem .7rem; border: 1px solid var(--color-border); border-radius: 0; color: var(--color-ink); background: var(--color-paper); font: inherit; font-size: .77rem; }
.catalog-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1px; margin-top: 3rem; background: var(--color-border); border: 1px solid var(--color-border); }
.cabin-card { background: var(--color-paper); } .cabin-card__media { position: relative; display: grid; place-items: center; aspect-ratio: 4 / 3; border-bottom: 1px solid var(--color-border); color: var(--color-forest); background: linear-gradient(135deg, var(--color-surface), var(--color-paper)); text-decoration: none; }
.cabin-card__media::before { content: ''; width: 32%; aspect-ratio: 3 / 4; border: 1px solid color-mix(in srgb, var(--color-forest) 48%, transparent); background: color-mix(in srgb, var(--color-forest) 16%, transparent); clip-path: polygon(50% 0, 100% 27%, 100% 100%, 0 100%, 0 27%); }
.cabin-card__media span { position: absolute; top: 1rem; left: 1rem; max-width: 70%; color: var(--color-muted); font-size: .6rem; overflow-wrap: anywhere; } .cabin-card__media b { position: absolute; right: 1rem; bottom: 1rem; font-size: 1.4rem; font-weight: 400; }
.cabin-card__media:has(.cabin-photo--loaded)::before { visibility: hidden; }
.cabin-card__media:has(.cabin-photo--loaded) b { padding-inline: .35rem; background: var(--color-paper); }
.cabin-card__body { padding: 1.5rem clamp(1.2rem, 3vw, 2.5rem) 2rem; } .cabin-card__meta { display: flex; justify-content: space-between; color: var(--color-muted); font-size: .65rem; letter-spacing: .06em; text-transform: uppercase; } .cabin-card h3 { margin: 1.3rem 0 .6rem; font-size: clamp(1.5rem, 3vw, 2.4rem); letter-spacing: -.06em; line-height: 1; } .cabin-card h3 a { color: inherit; text-decoration: none; } .cabin-card__body > p { min-height: 3.2rem; margin: 0; color: var(--color-muted); font-size: .82rem; line-height: 1.7; }
.cabin-card dl { display: flex; gap: 2rem; margin: 1.5rem 0; padding-block: 1rem; border-block: 1px solid var(--color-border); } .cabin-card dl div { display: grid; gap: .2rem; } dt { color: var(--color-muted); font-size: .65rem; } dd { margin: 0; font-size: .85rem; } .cabin-card ul { display: flex; flex-wrap: wrap; gap: .4rem 1rem; margin: 0 0 1.6rem; padding: 0; list-style: none; color: var(--color-forest); font-size: .68rem; } .cabin-card li::before { content: '·'; margin-right: .4rem; } .cabin-card__price { display: flex; justify-content: space-between; align-items: end; padding-top: 1rem; border-top: 1px solid var(--color-border); font-size: 1.2rem; } .cabin-card__price small { color: var(--color-muted); font-size: .62rem; } .catalog-empty { margin-top: 3rem; padding: 4rem 2rem; border-block: 1px solid var(--color-border); text-align: center; } .catalog-empty strong { font-size: 1.5rem; } .catalog-empty p { color: var(--color-muted); }
@media (max-width: 43.99rem) { .catalog-heading { display: block; } .catalog-heading > p { margin-top: 1.8rem; } .catalog-list__top { align-items: start; } .catalog-filters { grid-template-columns: 1fr 1fr; } .catalog-grid { grid-template-columns: 1fr; } }

</style>
