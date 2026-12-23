<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, useTemplateRef } from 'vue';
import { cmsHref, cmsText, externalLinkAttrs, useCms } from '../../composables/use-cms';
import type { PageContentBlock } from '../../types/cms';
import UiContainer from '../ui/ui-container.vue';

const props = defineProps<{ showTerritoryLink: boolean; content?: PageContentBlock }>();
const { site, brand } = useCms();
const title = computed(() => {
  const text = cmsText(props.content?.title);
  return !text || text === 'ТИШЬ' ? brand.value : text;
});
const continuation = computed(() => cmsText(props.content?.title_continuation));
const defaultDescriptor = 'Архитектурные дома среди леса и воды';
const descriptor = computed(() => cmsText(props.content?.subtitle) || cmsText(props.content?.body)
  || cmsText(site.value?.slogan, defaultDescriptor));
const forestCaption = computed(() => props.content?.items[0]);
const lakeCaption = computed(() => props.content?.items[1]);

function visibleHref(href: string) {
  if (props.showTerritoryLink) return href;
  const url = new URL(href, window.location.href);
  return url.origin === window.location.origin && url.pathname === '/' && url.hash === '#territory' ? '' : href;
}

const primaryHref = computed(() => visibleHref(cmsHref(props.content?.cta_url) || '#cabins'));
const secondaryHref = computed(() => {
  if (!props.content) return visibleHref('#territory');
  const href = cmsHref(props.content.secondary_cta_url);
  return href && cmsText(props.content.secondary_cta_label) ? visibleHref(href) : '';
});

const assetBase = new URL(import.meta.env.BASE_URL, import.meta.url);
const architecture = new URL('images/hero/hero-scene-01-architecture.webp', assetBase).href;
const forest = new URL('images/hero/hero-scene-02-forest.webp', assetBase).href;
const lake = new URL('images/hero/hero-scene-03-lake.webp', assetBase).href;

const hero = useTemplateRef('hero');
const stage = useTemplateRef('stage');
const animated = ref(false);
const progress = ref(0);
let motion: MediaQueryList | undefined;
let frame = 0;

function clamp(value: number) {
  return Math.max(0, Math.min(1, value));
}

function ramp(value: number, start: number, end: number) {
  return clamp((value - start) / (end - start));
}

function ease(value: number) {
  return value * value * (3 - 2 * value);
}

const scene = computed(() => {
  const p = progress.value;
  return {
    forest: ease(ramp(p, .20, .40)),
    lake: ease(ramp(p, .55, .75)),
    introCopy: 1 - ease(ramp(p, .18, .29)),
    forestCopy: ease(ramp(p, .32, .43)) * (1 - ease(ramp(p, .54, .64))),
    lakeCopy: ease(ramp(p, .67, .78)),
    guide: 1 - ease(ramp(p, .05, .22)),
    architectureZoom: 1 + .045 * ramp(p, 0, .40),
    forestZoom: 1 + .035 * ramp(p, .20, .75),
    lakeZoom: 1 + .035 * ramp(p, .55, 1),
  };
});

function updateProgress() {
  frame = 0;
  if (!hero.value || !stage.value) return;
  const bounds = hero.value.getBoundingClientRect();
  const distance = bounds.height - stage.value.offsetHeight;
  const next = distance > 0 ? clamp(-bounds.top / distance) : 0;
  // Treat the last CSS pixel as the end, including fractional layout heights.
  progress.value = distance > 0 && distance + bounds.top <= 1 ? 1 : next;
}

function scheduleProgress() {
  if (!frame) frame = requestAnimationFrame(updateProgress);
}

function stopTracking() {
  window.removeEventListener('scroll', scheduleProgress);
  window.removeEventListener('resize', scheduleProgress);
  if (frame) cancelAnimationFrame(frame);
  frame = 0;
}

function syncMotion() {
  if (motion?.matches) {
    stopTracking();
    animated.value = false;
    progress.value = 0;
    return;
  }

  animated.value = true;
  updateProgress();
  window.addEventListener('scroll', scheduleProgress, { passive: true });
  window.addEventListener('resize', scheduleProgress);
}

onMounted(() => {
  motion = window.matchMedia('(prefers-reduced-motion: reduce), (max-height: 30rem)');
  motion.addEventListener('change', syncMotion);
  syncMotion();
});

onUnmounted(() => {
  motion?.removeEventListener('change', syncMotion);
  stopTracking();
});
</script>

<template>
  <section ref="hero" class="hero" aria-labelledby="hero-title">
    <div ref="stage" class="hero__stage">
      <div class="hero__photos" aria-hidden="true">
        <div class="hero__photo hero__photo--architecture">
          <img :src="architecture" alt="" width="1672" height="941" fetchpriority="high"
            :style="{ transform: animated ? `scale(${scene.architectureZoom})` : undefined }" />
        </div>
        <!-- Keep each outgoing photo opaque underneath the incoming one. -->
        <div v-if="animated" class="hero__photo hero__photo--forest" :style="{ opacity: scene.forest }">
          <img :src="forest" alt="" width="1672" height="941" decoding="async" fetchpriority="low"
            :style="{ transform: `scale(${scene.forestZoom})` }" />
        </div>
        <div v-if="animated" class="hero__photo hero__photo--lake" :style="{ opacity: scene.lake }">
          <img :src="lake" alt="" width="1671" height="941" decoding="async" fetchpriority="low"
            :style="{ transform: `scale(${scene.lakeZoom})` }" />
        </div>
      </div>

      <UiContainer class="hero__content">
        <div class="hero__intro" :style="{ opacity: scene.introCopy }">
          <p class="hero__eyebrow">{{ cmsText(content?.eyebrow, 'Архитектура тишины — 01') }}</p>
          <h1 id="hero-title" :class="{ 'hero__title--long': title.length > 10 || continuation }">
            {{ title }}<template v-if="continuation"><br />{{ continuation }}</template>
          </h1>
          <p class="hero__descriptor">
            <template v-if="descriptor === defaultDescriptor">Архитектурные дома<br />среди леса и воды</template>
            <template v-else>{{ descriptor }}</template>
          </p>
          <div class="hero__actions" :inert="scene.introCopy < 1">
            <a v-if="primaryHref" class="hero__button" :href="primaryHref" v-bind="externalLinkAttrs(primaryHref)">{{ cmsText(content?.cta_label, 'Выбрать домик') }}</a>
            <a v-if="secondaryHref" class="hero__text-link" :href="secondaryHref" v-bind="externalLinkAttrs(secondaryHref)">{{ cmsText(content?.secondary_cta_label, 'Смотреть территорию') }}</a>
          </div>
        </div>
        <p v-if="animated" class="hero__line hero__line--forest" :style="{ opacity: scene.forestCopy }">
          {{ cmsText(forestCaption?.title, 'Ближе к природе.') }}<template v-if="cmsText(forestCaption?.text)"><br />{{ forestCaption?.text }}</template>
        </p>
        <p v-if="animated" class="hero__line hero__line--lake" :style="{ opacity: scene.lakeCopy }">
          {{ cmsText(lakeCaption?.title, 'Исчезнуть из шума.') }}<template v-if="!lakeCaption || cmsText(lakeCaption.text)"><br />{{ lakeCaption ? lakeCaption.text : 'Остаться в тишине.' }}</template>
        </p>

        <p v-if="animated" class="hero__guide" :style="{ opacity: scene.guide }" aria-hidden="true">
          Листайте <span>↓</span>
        </p>
      </UiContainer>
    </div>
  </section>
</template>

<style scoped>
.hero {
  min-block-size: 260svh;
  background: var(--color-dark);
}

.hero__stage {
  position: sticky;
  inset-block-start: 0;
  block-size: 100svh;
  overflow: clip;
  isolation: isolate;
}

.hero__photos,
.hero__photo,
.hero__photo::after,
.hero__photos::after {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.hero__photo::after,
.hero__photos::after {
  content: '';
}

.hero__photo img {
  inline-size: 100%;
  block-size: 100%;
  object-fit: cover;
  object-position: var(--focus-x) var(--focus-y, 50%);
  transform-origin: var(--focus-x) var(--focus-y, 50%);
}

.hero__photo--architecture {
  --focus-x: 64%;
  --focus-y: 86%;
}
.hero__photo--forest { --focus-x: 54%; }
.hero__photo--lake { --focus-x: 38%; }

.hero__photo--architecture::after {
  background: radial-gradient(ellipse at 12% 26%, color-mix(in srgb, var(--color-paper) 40%, transparent), transparent 57%);
}

.hero__photo--forest::after {
  background: radial-gradient(ellipse at 93% 66%, rgb(20 26 22 / .52), transparent 58%);
}

.hero__photo--lake::after {
  background: linear-gradient(180deg, transparent 36%, rgb(20 26 22 / .6) 76%, transparent);
}

.hero__photos::after {
  background: linear-gradient(180deg, transparent 74%, rgb(20 26 22 / .83));
}

.hero__content {
  position: relative;
  block-size: 100%;
}

.hero__intro {
  position: absolute;
  inset: max(6.5rem, 17%) var(--gutter) auto;
  inline-size: fit-content;
  max-inline-size: calc(100% - 2 * var(--gutter));
  color: var(--color-ink);
  overflow-wrap: anywhere;
}

.hero__eyebrow {
  margin: 0 0 var(--space-4);
  font-size: var(--type-label);
  font-weight: 800;
  letter-spacing: .08em;
  text-transform: uppercase;
}

h1 {
  margin: 0;
  font-size: clamp(5rem, min(13.7vw, 26svh), 15rem);
  font-weight: 800;
  letter-spacing: -.065em;
  line-height: .86;
}

h1.hero__title--long { font-size: clamp(2.5rem, 8vw, 8rem); }

.hero__descriptor {
  max-inline-size: 24ch;
  margin: var(--space-4) 0 0;
  font-size: clamp(1.125rem, 1rem + .5vw, 1.375rem);
  font-weight: 400;
  line-height: 1.4;
}

.hero__line {
  position: absolute;
  inset-inline: var(--gutter);
  margin: 0;
  color: var(--color-light);
  font-size: clamp(1.625rem, 3.6vw, 4rem);
  font-weight: 500;
  letter-spacing: -.035em;
  line-height: 1.12;
  text-wrap: balance;
  overflow-wrap: anywhere;
  pointer-events: none;
}

.hero__line--forest {
  inset-block-end: 31%;
  text-align: end;
}

.hero__line--lake {
  inset-block-end: 24%;
  font-size: clamp(1.875rem, 4.5vw, 5.375rem);
}

.hero__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  margin-block-start: clamp(var(--space-4), 2.2vw, var(--space-8));
  gap: var(--space-2) var(--space-6);
  font-size: .875rem;
  font-weight: 500;
}

.hero__actions a {
  display: inline-flex;
  align-items: center;
  min-block-size: 2.75rem;
  padding: .375rem 0;
}

.hero__actions .hero__button {
  padding-inline: 1.25rem;
  border-radius: .25rem;
  color: var(--color-light);
  background: var(--color-forest);
  font-weight: 800;
}

.hero__actions .hero__button:hover { background: var(--color-ink); }

.hero__text-link {
  color: inherit;
  text-decoration: underline;
  text-decoration-color: color-mix(in srgb, currentColor 55%, transparent);
  text-decoration-thickness: 1px;
  text-underline-offset: .32em;
}

.hero__text-link:hover { text-decoration-color: currentColor; }

.hero__actions a:focus-visible {
  outline: 2px solid var(--color-ink);
  outline-offset: 4px;
  box-shadow: 0 0 0 4px var(--color-paper);
}

.hero__guide {
  position: absolute;
  inset-inline-end: var(--gutter);

  inset-block-end: calc(var(--space-24) + env(safe-area-inset-bottom));
  margin: 0;
  color: var(--color-light);
  font-size: .8125rem;
  white-space: nowrap;
}

.hero__guide span { margin-inline-start: .5rem; }

@media (max-width: 70rem) {
  .hero { min-block-size: 230svh; }
}

@media (max-width: 52rem) {
  .hero { min-block-size: 172svh; }
  .hero__intro { inset-block-start: max(6.5rem, 13%); }
  h1 { font-size: clamp(3.75rem, 22vw, 10rem); }
}

@media (max-width: 52rem) and (orientation: portrait) {
  .hero__photo--architecture {
    --focus-x: 84%;
    background: var(--color-paper);
  }

  /* A shorter photo window avoids cutting off the cabin on portrait screens. */
  .hero__photo--architecture img {
    position: absolute;
    inset-block-end: 0;
    block-size: min(70%, 112vw);
    mask-image: linear-gradient(transparent, #000 20%);
  }

  .hero__photo--architecture::after { content: none; }
}

@media (max-width: 34rem) and (orientation: portrait) {
  .hero__photo--architecture img { block-size: min(60%, 126vw); }
}

@media (max-width: 34rem) {
  .hero__line--lake { inset-block-end: 26%; }
  .hero__actions { column-gap: var(--space-4); }
  .hero__actions .hero__button { padding-inline: var(--space-4); }
}

@media (prefers-reduced-motion: reduce), (max-height: 30rem) {
  .hero { min-block-size: 0; }
  .hero__stage { position: relative; block-size: max(100svh, 28rem); }
}
</style>
