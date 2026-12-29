<script setup lang="ts">
import { computed } from 'vue';
import { Link } from '@inertiajs/vue3';
import { cmsText, useCms } from '../../composables/use-cms';
import SiteHead from '../../components/layout/site-head.vue';
import type { PageContent } from '../../types/cms';
import SiteFooter from '../../components/layout/site-footer.vue';
import SiteHeader from '../../components/layout/site-header.vue';
import UiContainer from '../../components/ui/ui-container.vue';
import UiArrow from '../../components/ui/ui-arrow.vue';
import CabinPhoto from '../../components/cabins/cabin-photo.vue';
import type { CabinDetailData, ServiceData } from '../../types/cabins';

const props = defineProps<{ cabin: CabinDetailData; page_content: PageContent }>();
const { brand } = useCms();
const block = computed(() => props.page_content.cabin_detail);
const bookingLabel = computed(() => cmsText(block.value?.cta_label, 'Оставить заявку'));
const bookingNotice = 'Заявка не подтверждает бронирование.';
const bookingCopy = computed(() => {
  const text = cmsText(block.value?.body) || cmsText(block.value?.subtitle, 'Мы свяжемся, уточним детали и поможем выбрать подходящий домик.');
  return text.includes(bookingNotice) ? text : `${text} ${bookingNotice}`;
});
const bookingUrl = computed(() => `/?cabin=${encodeURIComponent(props.cabin.slug)}#booking`);
const additionalImages = computed(() => props.cabin.images.filter((image) => !image.is_cover).slice(0, 2));
function formatPrice(price: string | null) { return price ? `от ${new Intl.NumberFormat('ru-RU').format(Number(price))} ₽` : 'Цена по запросу'; }
function formatServicePrice({ price, price_type }: ServiceData) {
  if (price_type === 'free') return 'Бесплатно';
  if (price === null) return 'По запросу';
  const unit = price_type === 'per_hour' ? ' / час' : price_type === 'per_person' ? ' / чел.' : '';
  return `${new Intl.NumberFormat('ru-RU').format(Number(price))} ₽${unit}`;
}
</script>

<template>
  <SiteHead />
  <SiteHeader :links="[{ href: '/cabins/', label: 'Каталог' }, { href: bookingUrl, label: bookingLabel }]" />
  <main id="content">
    <section class="show-hero"><UiContainer><Link class="back-link" href="/cabins/">← Все домики</Link><p class="show-kicker">{{ cabin.cabin_type.name }} <span>{{ brand }} / 04</span></p><h1>{{ cabin.name }}</h1><p class="show-intro">{{ cabin.description || cabin.short_description }}</p></UiContainer></section>
    <section class="show-gallery" aria-label="Галерея домика">
      <UiContainer>
        <div v-reveal class="gallery-grid">
          <div class="gallery-slot gallery-slot--wide">
            <CabinPhoto :file-path="cabin.cover?.file_path" :alt="cabin.cover?.alt || cabin.name">
              <span>{{ cabin.cover?.asset_key || `cabin-${cabin.slug}-gallery` }}</span>
              <small>{{ cabin.cover?.alt || 'Медиагалерея домика' }}</small>
            </CabinPhoto>
          </div>
          <div v-for="image in additionalImages" :key="image.asset_key" class="gallery-slot">
            <span>{{ image.asset_key }}</span>
            <small>{{ image.alt || `Медиа домика ${cabin.name}` }}</small>
          </div>
        </div>
      </UiContainer>
    </section>
    <section class="show-facts"><UiContainer><div v-reveal class="facts-grid"><div><span>Вместимость</span><strong>до {{ cabin.max_guests }} гостей</strong></div><div><span>Площадь</span><strong>{{ cabin.area_sqm ? `${cabin.area_sqm} м²` : 'Уточняется' }}</strong></div><div><span>Стоимость</span><strong>{{ formatPrice(cabin.price_from) }}</strong><small v-if="cabin.price_is_demo">Цена демонстрационная</small></div></div></UiContainer></section>
    <section class="show-content"><UiContainer><div v-reveal class="content-columns"><div><p class="show-kicker">{{ cmsText(block?.eyebrow, '01 / Внутри') }}</p><h2 class="[overflow-wrap:anywhere]">{{ cmsText(block?.title, 'Пространство') }}<br /><em>{{ cmsText(block?.title_continuation, 'для себя.') }}</em></h2></div><div><p class="long-description">{{ cabin.description || cabin.short_description }}</p><ul class="amenity-list"><li v-for="amenity in cabin.amenities" :key="amenity.slug"><span>{{ amenity.icon }}</span>{{ amenity.name }}</li></ul></div></div></UiContainer></section>
    <section v-if="cabin.services.length" class="show-services"><UiContainer><p class="show-kicker">{{ cmsText(block?.items[0]?.title, '02 / Дополнительно') }}</p><h2 class="[overflow-wrap:anywhere]"><template v-if="cmsText(block?.items[0]?.text)">{{ block?.items[0]?.text }}</template><template v-else>Можно добавить<br /><em>к своему дню.</em></template></h2><div v-reveal class="service-grid"><article v-for="service in cabin.services" :key="service.slug"><h3>{{ service.name }}</h3><p>{{ service.description }}</p><strong>{{ formatServicePrice(service) }}</strong></article></div></UiContainer></section>
    <section v-if="cabin.scenarios.length" class="show-scenarios"><UiContainer><p class="show-kicker">{{ cmsText(block?.items[1]?.title, '03 / Сценарии') }}</p><div v-reveal class="scenario-list"><div v-for="scenario in cabin.scenarios" :key="scenario.slug"><span>0{{ cabin.scenarios.indexOf(scenario) + 1 }}</span><h3>{{ scenario.name }}</h3><p>{{ scenario.short_description }}</p></div></div></UiContainer></section>
    <section id="inquiry" class="show-cta"><UiContainer><p class="show-kicker">Ваш следующий шаг</p><h2 class="[overflow-wrap:anywhere]">Оставьте заявку<br /><em>на тихий день.</em></h2><p>{{ bookingCopy }}</p><a :href="bookingUrl" class="cta-button">{{ bookingLabel }} <UiArrow /></a></UiContainer></section>
  </main>
  <SiteFooter />
</template>

<style scoped>
.show-hero { padding-block: 4rem 7rem; border-bottom: 1px solid var(--color-border); } .back-link { color: var(--color-muted); font-size: .75rem; text-decoration: none; } .show-kicker { margin: 0 0 1.5rem; color: var(--color-forest); font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; } .show-kicker span { margin-left: 1rem; color: var(--color-muted); } .show-hero .show-kicker { margin-top: 7rem; } h1, h2 { margin: 0; font-weight: 500; letter-spacing: -.09em; line-height: .9; } h1 { font-size: clamp(4rem, 12vw, 12rem); } h2 { font-size: clamp(3rem, 7vw, 7rem); } h2 em { color: var(--color-muted); font-style: normal; } .show-intro { max-width: 42ch; margin: 2.5rem 0 0; color: var(--color-muted); font-size: 1rem; line-height: 1.8; }
.show-gallery { padding-block: 4rem; background: var(--color-surface); } .gallery-grid { display: grid; grid-template-columns: 1.4fr .8fr; grid-template-rows: repeat(2, minmax(13rem, 1fr)); gap: 1rem; } .gallery-slot { position: relative; display: flex; justify-content: space-between; align-items: end; min-height: 13rem; padding: 1rem; border: 1px solid var(--color-border); color: var(--color-forest); background: linear-gradient(145deg, var(--color-paper), var(--color-surface)); } .gallery-slot::before { content: ''; position: absolute; inset: 18% 28%; border: 1px solid color-mix(in srgb, var(--color-forest) 40%, transparent); clip-path: polygon(50% 0, 100% 28%, 100% 100%, 0 100%, 0 28%); } .gallery-slot--wide { grid-row: span 2; min-height: 27rem; } .gallery-slot span, .gallery-slot small { position: relative; z-index: 1; max-width: 65%; overflow-wrap: anywhere; font-size: .62rem; } .gallery-slot small { color: var(--color-muted); text-align: right; }
.gallery-slot--wide:has(.cabin-photo--loaded) { background: var(--color-surface); }
.gallery-slot--wide:has(.cabin-photo--loaded)::before { visibility: hidden; }
.show-facts { padding-block: 2rem; border-bottom: 1px solid var(--color-border); } .facts-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; } .facts-grid div { display: grid; gap: .35rem; padding: 1rem 0; } .facts-grid span, .facts-grid small { color: var(--color-muted); font-size: .7rem; } .facts-grid strong { font-size: 1.25rem; font-weight: 500; }
.show-content, .show-services, .show-scenarios, .show-cta { padding-block: clamp(6rem, 12vw, 11rem); } .content-columns { display: grid; grid-template-columns: 1fr 1fr; gap: 4rem; } .long-description { max-width: 44ch; margin: 0 0 3rem; color: var(--color-muted); line-height: 1.8; } .amenity-list { display: grid; grid-template-columns: 1fr 1fr; gap: .9rem; margin: 0; padding: 1.5rem 0; border-block: 1px solid var(--color-border); list-style: none; font-size: .8rem; } .amenity-list span { display: inline-block; width: 4.5rem; color: var(--color-muted); font-size: .65rem; }
.show-services { color: var(--color-light); background: var(--color-dark); } .show-services .show-kicker { color: var(--color-border); } .service-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; margin-top: 4rem; background: color-mix(in srgb, var(--color-light) 20%, transparent); } .service-grid article { min-height: 14rem; padding: 1.5rem; background: var(--color-dark); } .service-grid h3 { margin: 0 0 1rem; font-size: 1.15rem; } .service-grid p { min-height: 3.5rem; color: var(--color-border); font-size: .8rem; line-height: 1.6; } .service-grid strong { font-weight: 500; }
.show-scenarios { border-bottom: 1px solid var(--color-border); } .scenario-list { margin-top: 3rem; border-top: 1px solid var(--color-border); } .scenario-list > div { display: grid; grid-template-columns: 4rem 1fr 1fr; gap: 1rem; align-items: center; padding: 1.5rem 0; border-bottom: 1px solid var(--color-border); } .scenario-list span { color: var(--color-muted); font-size: .7rem; } .scenario-list h3, .scenario-list p { margin: 0; } .scenario-list h3 { font-size: 1.15rem; } .scenario-list p { color: var(--color-muted); font-size: .8rem; }
.show-cta { background: var(--color-surface); } .show-cta > .ui-container > p:not(.show-kicker) { max-width: 36ch; margin: 2rem 0; color: var(--color-muted); } .cta-button { display: inline-flex; justify-content: space-between; gap: 3rem; min-height: 3.2rem; padding: .8rem 1.2rem; color: var(--color-light); background: var(--color-forest); text-decoration: none; } .cta-button:hover { background: var(--color-ink); }
@media (max-width: 43.99rem) { .show-hero .show-kicker { margin-top: 5rem; } .gallery-grid { display: block; } .gallery-slot--wide { --cabin-photo-fit: contain; } .gallery-slot, .gallery-slot--wide { min-height: 15rem; margin-bottom: 1rem; } .facts-grid { grid-template-columns: 1fr; } .content-columns { display: block; } .content-columns > div + div { margin-top: 3rem; } .service-grid { grid-template-columns: 1fr; } .scenario-list > div { grid-template-columns: 3rem 1fr; } .scenario-list p { grid-column: 2; } }
</style>
