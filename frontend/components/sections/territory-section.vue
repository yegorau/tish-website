<script setup lang="ts">
import { computed, ref } from 'vue';
import CabinPhoto from '../cabins/cabin-photo.vue';
import UiContainer from '../ui/ui-container.vue';
import UiLink from '../ui/ui-link.vue';
import UiMediaPlaceholder from '../ui/ui-media-placeholder.vue';
import type { TerritoryPointData, TerritoryPointType, TerritoryServiceData } from '../../types/territory';
import { cmsHeading, cmsText } from '../../composables/use-cms';
import type { PageContentBlock } from '../../types/cms';

const props = defineProps<{ points: TerritoryPointData[]; content?: PageContentBlock }>();

/*!
 * Icon outlines adapted from Lucide, copyright (c) 2026 Lucide Icons and Contributors.
 *
 * Permission to use, copy, modify, and/or distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 *
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 */
const pointTypes: Record<TerritoryPointType, { label: string; icon: string; asset?: string }> = {
  cabin: { label: 'Домик', icon: 'M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8 M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z', asset: 'territory-point-cabin' },
  sauna: { label: 'Банная зона', icon: 'M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z', asset: 'territory-point-sauna' },
  campfire: { label: 'Костровая зона', icon: 'M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6  .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z', asset: 'territory-point-campfire' },
  parking: { label: 'Парковка', icon: 'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z M9 17V7h4a3 3 0 0 1 0 6H9' },
  pier: { label: 'Причал', icon: 'M12 6v16 M3 13H2a10 10 0 0 0 20 0h-1 M7 10h10 M12 2a2 2 0 1 0 0 4 2 2 0 0 0 0-4z', asset: 'territory-point-pier' },
  other: { label: 'Объект территории', icon: 'M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0z M12 7a3 3 0 1 0 0 6 3 3 0 0 0 0-6z' },
};

const selectedId = ref<number>();
const dismissedLabel = ref<number>();
const selectedPoint = computed(() => props.points.find(({ id }) => id === selectedId.value));
const priceFormat = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 });
const priceUnits = { fixed: '', per_person: ' за человека', per_hour: ' за час' };

function formatPrice({ price, price_type }: TerritoryServiceData) {
  if (price_type === 'free') return 'Бесплатно';
  if (price === null) return 'По запросу';
  return `${priceFormat.format(Number(price))} ₽${priceUnits[price_type]}`;
}
</script>

<template>
  <section id="territory" class="territory" aria-labelledby="territory-title">
    <UiContainer>
      <header v-reveal class="territory__heading">
        <p class="territory__eyebrow">{{ cmsText(content?.eyebrow, '06 / ТЕРРИТОРИЯ') }}</p>
        <h2 id="territory-title">{{ cmsHeading(content, 'Место, где можно замедлиться.') }}</h2>
        <p class="territory__subtitle">{{ cmsText(content?.subtitle) || cmsText(content?.body, 'Шесть архитектурных домов среди леса. Тропинки к воде, баня и пространства для отдыха — всё на одной территории.') }}</p>
      </header>

      <div v-if="points.length" class="territory__layout">
        <figure v-reveal.fade class="territory__map" aria-labelledby="territory-map-caption">
          <div class="territory__plan">
            <!-- The background and the marker plane share the same 16:9 bounds. -->
            <svg class="territory__background" data-asset-key="territory-map-background" viewBox="0 0 960 540" aria-hidden="true">
              <rect width="960" height="540" fill="var(--color-surface)" />
              <g fill="#b9c4b3" stroke="#a0ae9c" stroke-width="1">
                <path d="M0 0H639L596 63 516 91 449 72 404 39 278 66 228 115 123 128 91 187 98 225 66 289 0 315Z" />
                <path d="M0 335L81 319 124 353 187 381 204 463 167 540H0Z" />
                <path d="M404 0H741L705 75 632 139 562 155 522 118 609 74 642 14Z" />
              </g>
              <path d="M960 85C871 91 816 127 785 183S766 270 724 310 716 402 665 445 588 495 566 540H960Z" fill="#b5c5c9" stroke="#8eaaaf" stroke-width="2" />
              <path d="M45 540V473Q46 412 114 382L276 324Q341 302 385 257L469 216Q535 179 606 208 M115 382Q145 351 146 300L152 220Q156 170 209 145L313 99Q361 78 417 130L469 216 M276 324Q324 344 355 390T459 418Q546 413 599 385L665 355 M469 216Q489 233 504 278L530 343Q543 365 599 385 M599 385Q645 421 702 453" fill="none" stroke="#f5f0df" stroke-width="11" stroke-linecap="round" />

              <path d="M222 356 352 328 410 362 484 430 392 456 238 432Z" fill="none" stroke="#95a190" stroke-width="1.5" stroke-dasharray="6 5" />
              <g fill="var(--color-forest)" font-size="22" font-weight="500" letter-spacing="4">
                <text x="63" y="78">ЛЕС</text>
                <text x="805" y="290">ОЗЕРО</text>
              </g>
            </svg>

            <button
              v-for="point in points"
              :key="point.id"
              class="territory__marker"
              :class="{
                'territory__marker--cabin': point.point_type === 'cabin',
                'territory__marker--left-label': point.x_percent > 50,
                'territory__marker--below-label': point.y_percent < 45,
              }"
              :style="{ left: `${point.x_percent}%`, top: `${point.y_percent}%` }"
              type="button"
              :aria-label="`На схеме: ${point.name}`"
              :aria-pressed="selectedPoint?.id === point.id"
              aria-controls="territory-detail"
              @click="selectedId = point.id"
              @pointerenter="dismissedLabel = undefined"
              @focus="dismissedLabel = undefined"
              @keydown.esc="dismissedLabel = point.id"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path :d="pointTypes[point.point_type].icon" />
              </svg>
              <span v-if="dismissedLabel !== point.id" class="territory__marker-label" aria-hidden="true">{{ point.name }}</span>
            </button>
          </div>
          <figcaption id="territory-map-caption" class="territory__caption">Схема территории</figcaption>
        </figure>

        <div class="territory__directory">
          <h3 id="territory-list-title">Объекты на схеме</h3>
          <ul class="territory__list" role="list" aria-labelledby="territory-list-title">
            <li v-for="point in points" :key="point.id">
              <button
                class="territory__option"
                type="button"
                :aria-pressed="selectedPoint?.id === point.id"
                aria-controls="territory-detail"
                @click="selectedId = point.id"
              >
                {{ point.name }}
              </button>
            </li>
          </ul>
        </div>

        <div id="territory-detail" v-reveal="80" class="territory__detail">
          <p class="sr-only" role="status">{{ selectedPoint ? `Выбрано: ${selectedPoint.name}` : '' }}</p>
          <Transition name="territory-detail" @leave="(_, done) => done()">
            <article v-if="selectedPoint" :key="selectedPoint.id" class="territory__article" aria-labelledby="territory-point-title">
              <div>
                <p class="territory__category">{{ pointTypes[selectedPoint.point_type].label }}</p>
                <h3 id="territory-point-title">{{ selectedPoint.name }}</h3>
                <p v-if="selectedPoint.short_description" class="territory__description">{{ selectedPoint.short_description }}</p>
              </div>

              <div
                class="territory__media"
                :data-asset-key="selectedPoint.asset_key || pointTypes[selectedPoint.point_type].asset"
              >
                <CabinPhoto :file-path="selectedPoint.image_path" :alt="selectedPoint.image_alt ?? ''">
                  <UiMediaPlaceholder :label="`Фото · ${selectedPoint.name}`" aria-hidden="true" />
                </CabinPhoto>
              </div>

              <UiLink v-if="selectedPoint.cabin" inertia :href="selectedPoint.cabin.url" :aria-label="`Подробнее: ${selectedPoint.cabin.name}`">Подробнее</UiLink>
              <dl v-if="selectedPoint.service" class="territory__service">
                <dt>{{ selectedPoint.service.name === selectedPoint.name ? 'Стоимость' : selectedPoint.service.name }}</dt>
                <dd>{{ formatPrice(selectedPoint.service) }}</dd>
              </dl>
            </article>
          </Transition>
          <p v-if="!selectedPoint" class="territory__hint">Выберите объект на схеме или в списке, чтобы узнать о нём подробнее.</p>
        </div>
      </div>
      <p v-else class="territory__empty">Объекты территории скоро появятся на схеме.</p>
    </UiContainer>
  </section>
</template>

<style scoped>
@reference '../../style.css';

.territory {
  padding-block: var(--section-space);
  color: var(--ui-text);
  background: var(--color-paper);
}

.territory__heading {
  display: grid;
  gap: var(--space-4);
  align-items: end;
  padding-block-end: var(--space-8);
  border-block-end: 1px solid var(--ui-line);
}

.territory__eyebrow,
.territory__category {
  color: var(--ui-secondary);
  font-size: var(--type-label);
  font-weight: 500;
  letter-spacing: .06em;
}

.territory__heading h2 {
  max-inline-size: 15ch;
  font-size: var(--type-display);
  font-weight: 500;
  line-height: 1;
  letter-spacing: -.075em;
  text-wrap: balance;
}

.territory__subtitle {
  max-inline-size: 42ch;
  color: var(--ui-secondary);
  text-wrap: pretty;
}

.territory__layout {
  display: grid;
  gap: var(--space-8);
  padding-block-start: var(--space-8);
}

.territory__map {
  min-inline-size: 0;
  border: 1px solid var(--ui-line);
  background: var(--color-surface);
}

.territory__plan {
  position: relative;
  isolation: isolate;
  aspect-ratio: 16 / 9;
  margin: var(--space-4);
}

.territory__background {
  display: block;
  inline-size: 100%;
  block-size: 100%;
  border: 1px solid var(--ui-line);
  box-sizing: content-box;
  position: absolute;
  inset: -1px;
}

.territory__caption {
  padding: var(--space-2) var(--space-4);
  border-block-start: 1px solid var(--ui-line);
  color: var(--ui-secondary);
  font-size: var(--type-label);
}

.territory__marker {
  position: absolute;
  display: grid;
  place-items: center;
  inline-size: clamp(1.75rem, 3.4vw, 2.5rem);
  aspect-ratio: 1;
  transform: translate(-50%, -50%);
  cursor: pointer;
  color: var(--color-forest);
}

.territory__marker::before {
  position: absolute;
  inset: 2px;
  border: 1px solid currentColor;
  border-radius: 50%;
  background: var(--color-light);
  content: '';
}

.territory__marker--cabin::before { border-radius: 2px; }

.territory__marker svg {
  position: relative;
  inline-size: clamp(.875rem, 1.5vw, 1.25rem);
}

.territory__marker[aria-pressed='true'],
.territory__marker:focus-visible {
  z-index: 1;
  color: var(--color-light);
}

.territory__marker[aria-pressed='true']::before,
.territory__marker:focus-visible::before { background: var(--color-forest); }

.territory__marker-label {
  position: absolute;
  inset: auto auto 100% 0;
  display: none;
  inline-size: max-content;
  max-inline-size: 8rem;
  padding: var(--space-1) var(--space-2);
  color: var(--color-light);
  background: var(--color-dark);
  font-size: var(--type-label);
  line-height: 1.35;
  text-align: start;
  overflow-wrap: anywhere;
}

.territory__marker--left-label .territory__marker-label { inset-inline: auto 0; }
.territory__marker--below-label .territory__marker-label { inset-block: 100% auto; }
.territory__marker:focus-visible { z-index: 2; }
.territory__marker:focus-visible .territory__marker-label { display: block; }

.territory__directory { min-inline-size: 0; }

.territory__directory h3 {
  margin-block-end: var(--space-3);
  font-size: var(--type-body);
  font-weight: 800;
}

.territory__list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: var(--space-4);
}

.territory__option {
  inline-size: 100%;
  min-block-size: 2.75rem;
  padding: var(--space-2);
  border-block-start: 1px solid var(--ui-line);
  cursor: pointer;
  font-size: .875rem;
  font-weight: 500;
  text-align: start;
  overflow-wrap: anywhere;
}

.territory__option[aria-pressed='true'] {
  color: var(--color-light);
  background: var(--color-forest);
}

@media (hover: hover) and (pointer: fine) {
  .territory__marker:hover { z-index: 2; color: var(--color-light); }
  .territory__marker:hover::before { background: var(--color-forest); }
  .territory__marker:hover .territory__marker-label { display: block; }
  .territory__option:hover:not([aria-pressed='true']) { background: var(--ui-hover); }
}

.territory__detail {
  min-inline-size: 0;
  padding: var(--space-6);
  border: 1px solid var(--ui-line);
  background: var(--color-light);
  overflow-wrap: anywhere;
}

.territory__article { display: grid; justify-items: start; gap: var(--space-4); }

.territory__article h3 {
  margin-block-start: var(--space-1);
  font-size: var(--type-subtitle);
  font-weight: 500;
  line-height: 1.2;
  letter-spacing: -.025em;
}

.territory__description { margin-block-start: var(--space-3); }
.territory__media {
  position: relative;
  display: grid;
  grid-template-rows: minmax(0, 1fr);
  inline-size: 100%;
  aspect-ratio: 16 / 9;
  overflow: hidden;
}

.territory__media :deep(.media-placeholder) {
  display: grid;
  grid-template-rows: minmax(0, 1fr) auto;
}

.territory__media :deep(.media-placeholder__frame) { aspect-ratio: auto; }

.territory__service {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: var(--space-2) var(--space-4);
  inline-size: 100%;
  padding-block-start: var(--space-3);
  border-block-start: 1px solid var(--ui-line);
}

.territory__service dd { font-weight: 800; font-variant-numeric: tabular-nums; }
.territory__hint, .territory__empty { color: var(--ui-secondary); }
.territory__empty { padding-block-start: var(--space-6); }

.territory-detail-enter-active { transition: opacity 280ms cubic-bezier(.23, 1, .32, 1); }
.territory-detail-enter-from { opacity: 0; }

@media (prefers-reduced-motion: reduce) {
  .territory-detail-enter-active { transition: none; }
  .territory-detail-enter-from { opacity: 1; }
}

@media (width >= theme(--breakpoint-tablet)) {
  .territory__heading { grid-template-columns: minmax(0, 1.7fr) minmax(0, 1fr); }
  .territory__eyebrow { grid-column: 1 / -1; }
  .territory__list { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}

@media (width >= theme(--breakpoint-desktop)) {
  .territory__layout {
    grid-template-columns: minmax(0, 2.35fr) minmax(0, 1fr);
    grid-template-areas: 'map detail' 'list detail';
    align-items: start;
  }
  .territory__map { grid-area: map; }
  .territory__directory { grid-area: list; }
  .territory__detail { grid-area: detail; }
}
</style>
