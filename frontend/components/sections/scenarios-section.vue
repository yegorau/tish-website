<script setup lang="ts">
import { computed, reactive, ref, useTemplateRef } from 'vue';
import { Link } from '@inertiajs/vue3';
import UiContainer from '../ui/ui-container.vue';
import UiArrow from '../ui/ui-arrow.vue';
import type { ScenarioListData, ServiceData } from '../../types/cabins';
import { cmsHeading, cmsText } from '../../composables/use-cms';
import type { PageContentBlock } from '../../types/cms';

const props = defineProps<{ scenarios: ScenarioListData[]; content?: PageContentBlock }>();
const selectedId = ref<number>();
const selector = useTemplateRef<HTMLElement>('selector');
const failedImages = reactive(new Set<string>());
const priceFormat = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 });

const activeScenario = computed(() => (
  props.scenarios.find(({ id }) => id === selectedId.value) ?? props.scenarios[0]
));
const summary = computed(() => activeScenario.value?.short_description || activeScenario.value?.description);

function onSelectorKeydown(event: KeyboardEvent) {
  if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp' && event.key !== 'Home' && event.key !== 'End') return;
  const count = props.scenarios.length;
  if (!count) return;
  event.preventDefault();
  const current = activeScenario.value ? props.scenarios.indexOf(activeScenario.value) : 0;
  let next = current;
  if (event.key === 'ArrowDown') next = (current + 1) % count;
  else if (event.key === 'ArrowUp') next = (current - 1 + count) % count;
  else if (event.key === 'Home') next = 0;
  else next = count - 1;
  selectedId.value = props.scenarios[next].id;
  selector.value?.querySelectorAll<HTMLButtonElement>('.scenarios__option')[next]?.focus();
}

function markImageFailed(event: Event) {
  const path = (event.currentTarget as HTMLImageElement).getAttribute('src');
  if (path) failedImages.add(path);
}

function hideLeavingPanel(element: Element) {
  // The outgoing panel remains visible briefly, but its links must not stay interactive.
  element.setAttribute('inert', '');
  element.setAttribute('aria-hidden', 'true');
}

function formatPrice({ price, price_type }: ServiceData) {
  if (price_type === 'free') return 'Бесплатно';
  if (price === null) return 'Стоимость по запросу';
  const unit = price_type === 'per_hour' ? ' / час' : price_type === 'per_person' ? ' / чел.' : '';
  return `${priceFormat.format(Number(price))} ₽${unit}`;
}
</script>

<template>
  <section id="scenarios" class="scenarios" aria-labelledby="scenarios-title">
    <UiContainer>
      <div v-reveal class="scenarios__heading">
        <p class="scenarios__eyebrow">{{ cmsText(content?.eyebrow, '04 / СЦЕНАРИИ ОТДЫХА') }}</p>
        <h2 id="scenarios-title">{{ cmsHeading(content, 'У каждого — свой способ отдыхать.') }}</h2>
        <p v-if="cmsText(content?.subtitle) || cmsText(content?.body)" class="scenarios__lead">{{ cmsText(content?.subtitle) || cmsText(content?.body) }}</p>
      </div>

      <div v-if="activeScenario" class="scenarios__layout">
        <ol ref="selector" v-reveal class="scenarios__selector" role="list" aria-label="Сценарии отдыха" @keydown="onSelectorKeydown">
          <li v-for="(scenario, index) in scenarios" :key="scenario.id">
            <button
              class="scenarios__option"
              type="button"
              :aria-pressed="scenario.id === activeScenario.id"
              aria-controls="scenarios-detail"
              @click="selectedId = scenario.id"
            >
              <span class="scenarios__number" aria-hidden="true">{{ String(index + 1).padStart(2, '0') }}</span>
              <span class="scenarios__name">{{ scenario.name }}</span>
            </button>
          </li>
        </ol>

        <div id="scenarios-detail" v-reveal="80" class="scenarios__panel">
          <Transition name="scenario-panel" @before-leave="hideLeavingPanel">
            <article :key="activeScenario.slug" class="scenario-detail">
              <div class="scenario-detail__media">
                <img
                  v-if="activeScenario.image_path && !failedImages.has(activeScenario.image_path)"
                  :src="activeScenario.image_path"
                  :alt="activeScenario.image_alt ?? ''"
                  loading="lazy"
                  decoding="async"
                  :data-asset-key="activeScenario.image_key || undefined"
                  @error="markImageFailed"
                />
                <div v-else class="scenario-detail__placeholder" aria-hidden="true">
                  <span>{{ activeScenario.image_key || activeScenario.name }}</span>
                  <span>16:9</span>
                </div>
              </div>

              <div class="scenario-detail__copy">
                <div>
                  <h3>{{ activeScenario.name }}</h3>
                  <p v-if="summary" class="scenario-detail__description">{{ summary }}</p>
                </div>

                <div class="scenario-detail__relations">
                  <div v-if="activeScenario.cabins.length" class="scenario-detail__relation">
                    <p class="scenario-detail__label">Подходящие домики</p>
                    <ul role="list">
                      <li v-for="cabin in activeScenario.cabins" :key="cabin.slug">
                        <Link :href="cabin.url">{{ cabin.name }} <UiArrow /></Link>
                      </li>
                    </ul>
                  </div>

                  <div v-if="activeScenario.services.length" class="scenario-detail__relation">
                    <p class="scenario-detail__label">Дополнительно</p>
                    <ul role="list">
                      <li v-for="service in activeScenario.services" :key="service.slug">
                        <span>{{ service.name }}</span>
                        <small>{{ formatPrice(service) }}</small>
                      </li>
                    </ul>
                  </div>
                </div>
              </div>
            </article>
          </Transition>
        </div>
      </div>

      <div v-else class="scenarios__empty">
        <p>Сценарии отдыха появятся здесь позже.</p>
      </div>
    </UiContainer>
  </section>
</template>

<style scoped>
@reference '../../style.css';

.scenarios {
  --scenario-duration: 420ms;
  --scenario-ease: cubic-bezier(.22, 1, .36, 1);
  padding-block: var(--section-space);
  background: var(--color-paper);
  color: var(--color-ink);
}

.scenarios__heading {
  display: grid;
  gap: var(--space-6);
  padding-block-end: var(--space-12);
  border-block-end: 1px solid var(--color-border);
}

.scenarios__eyebrow,
.scenario-detail__label {
  margin: 0;
  color: var(--color-forest);
  font-size: var(--type-label);
  font-weight: 500;
  letter-spacing: .06em;
  text-transform: uppercase;
}

.scenarios__heading h2 {
  max-inline-size: 13ch;
  margin: 0;
  font-size: var(--type-display);
  font-weight: 500;
  letter-spacing: -.08em;
  line-height: .92;
  text-wrap: balance;
}

.scenarios__lead { max-inline-size: 50ch; }

.scenarios__layout {
  display: grid;
  gap: var(--space-8);
  padding-block-start: var(--space-8);
}

.scenarios__selector {
  display: grid;
  align-content: start;
  border-block-start: 1px solid var(--color-border);
}

.scenarios__option {
  display: grid;
  grid-template-columns: 2.5rem minmax(0, 1fr);
  gap: var(--space-4);
  align-items: baseline;
  inline-size: 100%;
  padding: var(--space-4) 0;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  color: color-mix(in srgb, var(--color-forest) 68%, var(--color-muted));
  background: transparent;
  cursor: pointer;
  font: inherit;
  text-align: start;
  transition: color var(--scenario-duration) var(--scenario-ease);
}

@media (hover: hover) {
  .scenarios__option:hover {
    color: var(--color-ink);
  }
}

.scenarios__option[aria-pressed='true'] {
  color: var(--color-ink);
}

.scenarios__option[aria-pressed='true'] .scenarios__name {
  transform: scale(1);
}

.scenarios__option[aria-pressed='true'] .scenarios__number {
  text-decoration: underline;
  text-underline-offset: .35em;
}

.scenarios__number {
  color: var(--color-forest);
  font-size: var(--type-label);
  font-weight: 500;
  font-variant-numeric: tabular-nums;
}

.scenarios__name {
  display: inline-block;
  font-size: clamp(1.5rem, 4.2vw, 3.65rem);
  font-weight: 500;
  letter-spacing: -.06em;
  line-height: 1.12;
  overflow-wrap: anywhere;
  transform: scale(.86);
  transform-origin: left center;
  transition: transform var(--scenario-duration) var(--scenario-ease);
}

.scenarios__panel {
  position: relative;
  isolation: isolate;
}

.scenario-detail,
.scenarios__panel {
  min-inline-size: 0;
  overflow-wrap: anywhere;
}

.scenario-detail__media {
  overflow: hidden;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  aspect-ratio: 16 / 9;
}

.scenario-detail__media img,
.scenario-detail__placeholder {
  display: block;
  inline-size: 100%;
  block-size: 100%;
}

.scenario-detail__media img {
  object-fit: cover;
}

.scenario-detail__placeholder {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: var(--space-4);
  padding: var(--space-4);
  color: var(--color-forest);
  background:
    linear-gradient(var(--color-forest), var(--color-forest)) center / 2rem 1px no-repeat,
    linear-gradient(var(--color-forest), var(--color-forest)) center / 1px 2rem no-repeat;
  font-size: var(--type-label);
  letter-spacing: .04em;
  text-transform: uppercase;
}

.scenario-detail__copy {
  display: grid;
  gap: var(--space-8);
  padding-block-start: var(--space-8);
}

.scenario-detail__copy h3 {
  font-size: var(--type-title);
  font-weight: 500;
  letter-spacing: -.07em;
  line-height: 1.06;
}

.scenario-detail__description {
  max-inline-size: 42ch;
  margin-block-start: var(--space-4);
  color: var(--color-forest);
  font-size: 1.05rem;
  line-height: 1.5;
}

.scenario-detail__relations {
  display: grid;
  gap: var(--space-6);
}

.scenario-detail__relation {
  border-block-start: 1px solid var(--color-border);
}

.scenario-detail__label {
  padding-block: var(--space-3);
}

.scenario-detail__relation ul {
  display: grid;
  gap: var(--space-2);
  margin: 0;
  padding: 0;
  list-style: none;
}

.scenario-detail__relation li {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-1) var(--space-3);
  padding-block: var(--space-2);
  border-block-end: 1px solid var(--color-border);
}

.scenario-detail__relation a {
  color: var(--color-ink);
  text-decoration: underline;
  text-underline-offset: .22em;
}

.scenario-detail__relation a:hover,
.scenario-detail__relation a:focus-visible {
  color: var(--color-forest);
}

.scenario-detail__relation small {
  color: var(--color-forest);
  font-size: var(--type-label);
  font-variant-numeric: tabular-nums;
}

.scenarios__empty {
  padding-block: var(--space-12);
  color: var(--color-muted);
  border-block-end: 1px solid var(--color-border);
}

.scenarios__empty p {
  margin: 0;
}

@media (prefers-reduced-motion: no-preference) {
  .scenario-panel-enter-active,
  .scenario-panel-leave-active {
    transition: opacity var(--scenario-duration) var(--scenario-ease);
  }

  .scenario-panel-leave-active {
    position: absolute;
    inset: 0 0 auto;
    z-index: -1;
    pointer-events: none;
  }

  .scenario-panel-enter-from,
  .scenario-panel-leave-to {
    opacity: 0;
  }
}

@media (width >= theme(--breakpoint-tablet)) {
  .scenarios__heading {
    grid-template-columns: 1fr 2fr;
    gap: var(--space-8);
    align-items: end;
  }

  .scenarios__layout {
    grid-template-columns: minmax(17rem, 1fr) minmax(0, 2fr);
    gap: clamp(var(--space-8), 7vw, var(--space-24));
  }


  .scenarios__option {
    padding-block: var(--space-6);
  }
}

@media (width >= theme(--breakpoint-desktop)) {
  .scenarios__heading {
    grid-template-columns: 1fr 3fr;
  }

  .scenarios__layout {
    grid-template-columns: minmax(22rem, 5fr) minmax(0, 7fr);
  }

  .scenario-detail__copy {
    grid-template-columns: minmax(0, 1.1fr) minmax(15rem, .9fr);
    gap: var(--space-12);
    align-items: start;
  }
}

@media (max-width: 43.99rem) {
  .scenarios__heading {
    gap: var(--space-4);
    padding-block-end: var(--space-8);
  }

  .scenarios__option {
    grid-template-columns: 1.75rem minmax(0, 1fr);
    gap: var(--space-2);
    min-block-size: 3rem;
    padding-block: var(--space-3);
  }


  .scenarios__name {
    font-size: clamp(1.25rem, 7vw, 2rem);
  }
}

@media (prefers-reduced-motion: reduce) {
  .scenarios__option,
  .scenarios__name {
    transition: none;
  }
}
</style>
