<script setup lang="ts">
import { computed, reactive, ref, useTemplateRef } from 'vue';
import UiContainer from '../ui/ui-container.vue';
import type { ServiceData } from '../../types/cabins';
import { cmsHeading, cmsText } from '../../composables/use-cms';
import type { PageContentBlock } from '../../types/cms';

const props = defineProps<{ services: ServiceData[]; content?: PageContentBlock }>();

const selectedSlug = ref<string>();
const selector = useTemplateRef<HTMLElement>('selector');
const failedImages = reactive(new Set<string>());
const priceFormat = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 });

const PRICE_TYPE_LABELS: Record<string, string> = {
  fixed: 'за услугу',
  per_person: 'за человека',
  per_hour: 'за час',
  free: 'бесплатно',
};

const activeService = computed(() => (
  props.services.find(({ slug }) => slug === selectedSlug.value) ?? props.services[0]
));

function onSelectorKeydown(event: KeyboardEvent) {
  if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp' && event.key !== 'Home' && event.key !== 'End') return;
  const count = props.services.length;
  if (!count) return;
  event.preventDefault();
  const current = activeService.value ? props.services.indexOf(activeService.value) : 0;
  let next = current;
  if (event.key === 'ArrowDown') next = (current + 1) % count;
  else if (event.key === 'ArrowUp') next = (current - 1 + count) % count;
  else if (event.key === 'Home') next = 0;
  else next = count - 1;
  selectedSlug.value = props.services[next].slug;
  selector.value?.querySelectorAll<HTMLButtonElement>('.services__option')[next]?.focus();
}

function markImageFailed(event: Event) {
  const path = (event.currentTarget as HTMLImageElement).getAttribute('src');
  if (path) failedImages.add(path);
}

function hideLeavingPanel(element: Element) {
  // Уходящая панель остаётся видимой короткое время, но не должна быть интерактивной.
  element.setAttribute('inert', '');
  element.setAttribute('aria-hidden', 'true');
}

function priceValue({ price, price_type }: ServiceData) {
  if (price_type === 'free') return 'Бесплатно';
  if (price === null) return 'По запросу';
  return `${priceFormat.format(Number(price))} ₽`;
}

function priceUnit({ price_type }: ServiceData) {
  return PRICE_TYPE_LABELS[price_type] ?? '';
}
</script>

<template>
  <section id="services" class="services" data-tone="dark" aria-labelledby="services-title">
    <UiContainer>
      <div v-reveal class="services__heading">
        <p class="services__eyebrow">{{ cmsText(content?.eyebrow, '05 / ДОПОЛНИТЕЛЬНЫЕ УСЛУГИ') }}</p>
        <h2 id="services-title">{{ cmsHeading(content, 'Отдых состоит из деталей.') }}</h2>
        <p class="services__subtitle">{{ cmsText(content?.subtitle) || cmsText(content?.body, 'Баня, горячий чан, завтраки и всё, что делает время за городом особенным.') }}</p>
      </div>

      <div v-if="activeService" class="services__layout">
        <ol ref="selector" v-reveal class="services__selector" role="list" aria-label="Дополнительные услуги" @keydown="onSelectorKeydown">
          <li v-for="(service, index) in services" :key="service.slug">
            <button
              class="services__option"
              type="button"
              :aria-pressed="service.slug === activeService.slug"
              aria-controls="services-detail"
              @click="selectedSlug = service.slug"
            >
              <span class="services__number" aria-hidden="true">{{ String(index + 1).padStart(2, '0') }}</span>
              <span class="services__name">{{ service.name }}</span>
              <span class="services__price" aria-hidden="true">{{ priceValue(service) }}</span>
            </button>
          </li>
        </ol>

        <div id="services-detail" v-reveal="80" class="services__panel">
          <Transition name="service-panel" @before-leave="hideLeavingPanel">
            <article :key="activeService.slug" class="service-detail">
              <div class="service-detail__media">
                <img
                  v-if="activeService.image_path && !failedImages.has(activeService.image_path)"
                  :src="activeService.image_path"
                  :alt="activeService.image_alt ?? ''"
                  loading="lazy"
                  decoding="async"
                  :data-asset-key="activeService.image_key || undefined"
                  @error="markImageFailed"
                />
                <div v-else class="service-detail__placeholder" aria-hidden="true">
                  <span>{{ activeService.image_key || activeService.slug }}</span>
                  <span>4:3</span>
                </div>
              </div>

              <div class="service-detail__copy">
                <h3>{{ activeService.name }}</h3>
                <p v-if="activeService.description" class="service-detail__description">{{ activeService.description }}</p>

                <dl class="service-detail__terms">
                  <div class="service-detail__term">
                    <dt>Стоимость</dt>
                    <dd class="service-detail__price">{{ priceValue(activeService) }}</dd>
                  </div>
                  <div class="service-detail__term">
                    <dt>Оплата</dt>
                    <dd>{{ priceUnit(activeService) }}</dd>
                  </div>
                </dl>
              </div>
            </article>
          </Transition>
        </div>
      </div>

      <div v-else class="services__empty">
        <p>Дополнительные услуги появятся здесь позже.</p>
      </div>
    </UiContainer>
  </section>
</template>

<style scoped>
@reference '../../style.css';

.services {
  --service-duration: 420ms;
  --service-ease: cubic-bezier(.22, 1, .36, 1);
  padding-block: var(--section-space);
}

.services__heading {
  display: grid;
  gap: var(--space-4);
  padding-block-end: var(--space-12);
  border-block-end: 1px solid var(--ui-line);
}

.services__eyebrow {
  margin: 0;
  color: var(--ui-secondary);
  font-size: var(--type-label);
  font-weight: 500;
  letter-spacing: .06em;
}

.services__heading h2 {
  max-inline-size: 13ch;
  margin: 0;
  font-size: var(--type-display);
  font-weight: 500;
  letter-spacing: -.08em;
  line-height: .92;
  text-wrap: balance;
}

.services__subtitle {
  max-inline-size: 44ch;
  margin: 0;
  color: var(--ui-secondary);
  font-size: 1.05rem;
  line-height: 1.5;
}

.services__layout {
  display: grid;
  gap: var(--space-8);
  padding-block-start: var(--space-8);
}

.services__selector {
  display: grid;
  align-content: start;
  border-block-start: 1px solid var(--ui-line);
}

.services__option {
  display: grid;
  grid-template-columns: 2.5rem minmax(0, 1fr) auto;
  gap: var(--space-4);
  align-items: baseline;
  inline-size: 100%;
  min-block-size: 3.5rem;
  padding: var(--space-4) 0;
  border: 0;
  border-block-end: 1px solid var(--ui-line);
  color: color-mix(in srgb, var(--ui-text) 62%, transparent);
  background: transparent;
  cursor: pointer;
  font: inherit;
  text-align: start;
  transition: color var(--service-duration) var(--service-ease);
}

@media (hover: hover) {
  .services__option:hover {
    color: var(--ui-text);
  }
}

.services__option[aria-pressed='true'] {
  color: var(--ui-text);
}

.services__option[aria-pressed='true'] .services__name {
  transform: scale(1);
}

.services__option[aria-pressed='true'] .services__number {
  text-decoration: underline;
  text-underline-offset: .35em;
}

.services__number {
  color: var(--ui-secondary);
  font-size: var(--type-label);
  font-weight: 500;
  font-variant-numeric: tabular-nums;
}

.services__name {
  display: inline-block;
  font-size: clamp(1.35rem, 4.2vw, 3.25rem);
  font-weight: 500;
  letter-spacing: -.06em;
  line-height: 1.12;
  overflow-wrap: anywhere;
  transform: scale(.84);
  transform-origin: left center;
  transition:
    transform var(--service-duration) var(--service-ease),
    color var(--service-duration) var(--service-ease);
}

.services__price {
  color: var(--ui-secondary);
  font-size: var(--type-label);
  font-weight: 500;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.services__panel {
  position: relative;
  isolation: isolate;
}

.service-detail,
.services__panel {
  min-inline-size: 0;
  overflow-wrap: anywhere;
}

.service-detail__media {
  overflow: hidden;
  background: var(--color-forest);
  border: 1px solid var(--ui-line);
  aspect-ratio: 4 / 3;
}

.service-detail__media img,
.service-detail__placeholder {
  display: block;
  inline-size: 100%;
  block-size: 100%;
}

.service-detail__media img {
  object-fit: cover;
}

.service-detail__placeholder {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: var(--space-4);
  padding: var(--space-4);
  color: var(--ui-secondary);
  background:
    linear-gradient(var(--ui-line), var(--ui-line)) center / 2rem 1px no-repeat,
    linear-gradient(var(--ui-line), var(--ui-line)) center / 1px 2rem no-repeat;
  font-size: var(--type-label);
  letter-spacing: .04em;
  text-transform: uppercase;
}

.service-detail__copy {
  display: grid;
  gap: var(--space-4);
  padding-block-start: var(--space-6);
}

.service-detail__copy h3 {
  margin: 0;
  font-size: var(--type-title);
  font-weight: 500;
  letter-spacing: -.07em;
  line-height: 1.06;
}

.service-detail__description {
  max-inline-size: 44ch;
  margin: 0;
  color: var(--ui-secondary);
  line-height: 1.5;
}

.service-detail__terms {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--space-4);
  margin: var(--space-2) 0 0;
}

.service-detail__term {
  padding-block-start: var(--space-4);
  border-block-start: 1px solid var(--ui-line);
}

.service-detail__term dt {
  color: var(--ui-secondary);
  font-size: var(--type-label);
  font-weight: 500;
  letter-spacing: .06em;
  text-transform: uppercase;
}

.service-detail__term dd {
  margin: var(--space-2) 0 0;
  font-variant-numeric: tabular-nums;
}

.service-detail__price {
  font-size: clamp(1.5rem, 1rem + 1.6vw, 2.25rem);
  font-weight: 500;
  letter-spacing: -.04em;
}

.services__empty {
  padding-block: var(--space-12);
  color: var(--ui-secondary);
  border-block-end: 1px solid var(--ui-line);
}

.services__empty p {
  margin: 0;
}

@media (prefers-reduced-motion: no-preference) {
  .service-panel-enter-active,
  .service-panel-leave-active {
    transition: opacity var(--service-duration) var(--service-ease);
  }

  .service-panel-leave-active {
    position: absolute;
    inset: 0 0 auto;
    z-index: -1;
    pointer-events: none;
  }

  .service-panel-enter-from,
  .service-panel-leave-to {
    opacity: 0;
  }
}

@media (width >= theme(--breakpoint-tablet)) {
  .services__heading {
    grid-template-columns: 1fr 2fr;
    gap: var(--space-8);
    align-items: end;
  }

  .services__eyebrow {
    grid-column: 1 / -1;
  }

  .services__layout {
    grid-template-columns: minmax(0, 7fr) minmax(17rem, 5fr);
    gap: clamp(var(--space-8), 6vw, var(--space-24));
    align-items: start;
  }

  .services__option {
    padding-block: var(--space-5);
  }
}

@media (width >= theme(--breakpoint-desktop)) {
  .services__heading {
    grid-template-columns: 1fr 3fr;
  }

  .services__eyebrow {
    grid-column: auto;
  }

  .services__layout {
    grid-template-columns: minmax(0, 7fr) minmax(22rem, 5fr);
  }
}

@media (max-width: 43.99rem) {
  .services__heading {
    padding-block-end: var(--space-8);
  }

  .services__option {
    grid-template-columns: 1.75rem minmax(0, 1fr);
    gap: var(--space-2) var(--space-3);
    padding-block: var(--space-3);
  }

  .services__price {
    grid-column: 2;
  }

  .services__name {
    font-size: clamp(1.25rem, 6.4vw, 2rem);
  }
}

@media (prefers-reduced-motion: reduce) {
  .services__option,
  .services__name {
    transition: none;
  }
}
</style>
