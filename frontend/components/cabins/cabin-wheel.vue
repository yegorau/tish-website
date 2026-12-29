<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { Link } from '@inertiajs/vue3';
import type { CabinCardData } from '../../types/cabins';
import CabinPhoto from './cabin-photo.vue';
import UiArrow from '../ui/ui-arrow.vue';

import { cmsText } from '../../composables/use-cms';
import type { PageContentBlock } from '../../types/cms';

const props = defineProps<{ cabins: CabinCardData[]; content?: PageContentBlock }>();
const eyebrow = computed(() => cmsText(props.content?.eyebrow, 'Выбор пространства').replace(/^\+\s*/, '') || 'Выбор пространства');

const selectedIndex = ref(0);
const wheelElement = ref<HTMLElement | null>(null);
const mobileList = ref<HTMLOListElement | null>(null);
const failedCoverPaths = ref(new Set<string>());
const WHEEL_THRESHOLD = 14;
const WHEEL_GESTURE_GAP = 110;
let wheelDelta = 0;
let lastWheelTime = -Infinity;
let lastWheelDirection = 0;
let wheelStepTaken = false;
let dragStart: { pointerId: number; x: number; y: number } | null = null;

const selectedCabin = computed(() => props.cabins[selectedIndex.value] ?? null);
const coverPath = computed(() => {
  const path = selectedCabin.value?.cover?.file_path;
  return path && !failedCoverPaths.value.has(path) ? path : undefined;
});
const selectionCount = computed(() => `${String(selectedIndex.value + 1).padStart(2, '0')} / ${String(props.cabins.length).padStart(2, '0')}`);
const formattedPrice = computed(() => {
  const price = selectedCabin.value?.price_from;
  if (!price) return 'Цена по запросу';
  return `от ${new Intl.NumberFormat('ru-RU').format(Number(price))} ₽`;
});
const dialRotation = computed(() => ({ transform: `rotate(${-selectedIndex.value * 30}deg)` }));

const visibleTicks = Array.from({ length: 60 }, (_, index) => index);

function select(index: number) {
  selectedIndex.value = Math.max(0, Math.min(index, props.cabins.length - 1));
}

function revealMobileSelection() {
  const list = mobileList.value;
  const active = list?.querySelector('[aria-pressed="true"]');
  if (!list?.clientWidth || !active) return;

  const viewport = list.getBoundingClientRect();
  const button = active.getBoundingClientRect();
  if (button.left < viewport.left) list.scrollLeft += button.left - viewport.left;
  else if (button.right > viewport.right) list.scrollLeft += button.right - viewport.right;
}

watch(selectedIndex, revealMobileSelection, { flush: 'post' });
watch(mobileList, (list, _, onCleanup) => {
  if (!list) return;
  const observer = new ResizeObserver(revealMobileSelection);
  observer.observe(list);
  onCleanup(() => observer.disconnect());
}, { flush: 'post' });

function moveSelection(direction: 1 | -1) {
  select(selectedIndex.value + direction);
}

function onWheel(event: WheelEvent) {
  if (!(event.target instanceof Element)) return;
  if (!event.target.closest('.cabin-wheel__surface, .cabin-wheel__option')) return;
  const mode = event.deltaMode;
  if (event.ctrlKey || Math.abs(event.deltaY) <= Math.abs(event.deltaX)) return;

  const direction = event.deltaY > 0 ? 1 : -1;
  const now = performance.now();
  // Pixel deltas can continue through trackpad inertia. Line/page events already represent steps.
  const continuesGesture = mode === WheelEvent.DOM_DELTA_PIXEL
    && direction === lastWheelDirection
    && now - lastWheelTime < WHEEL_GESTURE_GAP;
  if (!continuesGesture) {
    wheelDelta = 0;
    wheelStepTaken = false;
  }
  lastWheelTime = now;
  lastWheelDirection = direction;

  if (wheelStepTaken) {
    event.preventDefault();
    return;
  }
  const nextIndex = selectedIndex.value + direction;
  if (nextIndex < 0 || nextIndex >= props.cabins.length) return;

  event.preventDefault();
  let unit = 1;
  if (mode === WheelEvent.DOM_DELTA_LINE) unit = 16;
  if (mode === WheelEvent.DOM_DELTA_PAGE) unit = window.innerHeight;
  wheelDelta += Math.abs(event.deltaY) * unit;
  if (wheelDelta < WHEEL_THRESHOLD) return;
  moveSelection(direction);
  wheelStepTaken = true;
}

function onPointerDown(event: PointerEvent) {
  if (!event.isPrimary || event.button !== 0) return;
  dragStart = { pointerId: event.pointerId, x: event.clientX, y: event.clientY };
}

function onPointerMove(event: PointerEvent) {
  const wheel = wheelElement.value;
  if (!wheel || dragStart?.pointerId !== event.pointerId || wheel.hasPointerCapture(event.pointerId)) return;
  const distanceX = Math.abs(event.clientX - dragStart.x);
  const distanceY = Math.abs(event.clientY - dragStart.y);
  if (Math.max(distanceX, distanceY) <= 8) return;
  if (distanceX >= distanceY) {
    cancelDrag(event);
    return;
  }
  wheel.setPointerCapture(event.pointerId);
}

function onPointerUp(event: PointerEvent) {
  if (dragStart?.pointerId !== event.pointerId) return;
  const distance = event.clientY - dragStart.y;
  if (wheelElement.value?.hasPointerCapture(event.pointerId) && Math.abs(distance) > 32) {
    moveSelection(distance < 0 ? 1 : -1);
  }
  cancelDrag(event);
}

function cancelDrag(event: PointerEvent) {
  if (dragStart?.pointerId === event.pointerId) dragStart = null;
}

function onPointerLeave(event: PointerEvent) {
  if (!wheelElement.value?.hasPointerCapture(event.pointerId)) cancelDrag(event);
}

function onKeydown(event: KeyboardEvent) {
  if (event.key === 'ArrowDown' || event.key === 'ArrowRight') {
    event.preventDefault();
    moveSelection(1);
  } else if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') {
    event.preventDefault();
    moveSelection(-1);
  } else if (event.key === 'Home') {
    event.preventDefault();
    select(0);
  } else if (event.key === 'End') {
    event.preventDefault();
    select(props.cabins.length - 1);
  } else {
    return;
  }

  if (event.target instanceof HTMLButtonElement) {
    wheelElement.value?.querySelectorAll<HTMLButtonElement>('.cabin-wheel__option')[selectedIndex.value]?.focus({ preventScroll: true });
  }
}
</script>

<template>
  <section class="cabin-choice" :class="{ 'cabin-choice--with-cabins': cabins.length }" aria-labelledby="cabin-choice-title">
    <div class="cabin-choice__intro">
      <div>
        <p class="section-kicker"><span aria-hidden="true">+</span> {{ eyebrow }}</p>
        <h2 id="cabin-choice-title">
          <span class="cabin-choice__title">{{ cmsText(content?.title, 'Домики, в которых') }}<br /><em>{{ cmsText(content?.title_continuation, 'слышно себя.') }}</em></span>
          <span v-if="cabins.length" class="cabin-choice__mobile-title section-kicker"><span aria-hidden="true">+</span> {{ eyebrow }}</span>
        </h2>
      </div>
      <p class="cabin-choice__lead">{{ cmsText(content?.subtitle, 'Выберите свой ритм отдыха.') }}<br /><span>{{ cmsText(content?.body, 'Каждый дом — отдельный сценарий тишины.') }}</span></p>
      <p v-if="cabins.length" class="cabin-choice__mobile-index">{{ selectionCount }}</p>
    </div>

    <div v-if="cabins.length" class="cabin-choice__layout">
      <ol ref="mobileList" class="cabin-choice__mobile-list" role="list" aria-label="Выбор домика">
        <li v-for="(cabin, index) in cabins" :key="cabin.slug">
          <button
            type="button"
            class="cabin-choice__mobile-option"
            :aria-pressed="index === selectedIndex"
            @click="select(index)"
          >
            {{ cabin.name }}
          </button>
        </li>
      </ol>
      <div
        ref="wheelElement"
        class="cabin-wheel"
        role="region"
        aria-label="Выбор домика"
        tabindex="0"
        @wheel="onWheel"
        @keydown="onKeydown"
        @pointerdown="onPointerDown"
        @pointermove="onPointerMove"
        @pointerup="onPointerUp"
        @pointercancel="cancelDrag"
        @pointerleave="onPointerLeave"
        @lostpointercapture.self="cancelDrag"
      >
        <div class="cabin-wheel__hint">Прокрутите или потяните<br />чтобы выбрать домик</div>
        <div class="cabin-wheel__surface" aria-hidden="true">
          <div class="cabin-wheel__dial" :style="dialRotation">
            <span v-for="tick in visibleTicks" :key="tick" class="cabin-wheel__tick" :class="{ 'is-major': tick % 5 === 0 }" :style="{ transform: `rotate(${tick * 6}deg)` }"></span>
            <span class="cabin-wheel__inner-ring"></span>
            <span class="cabin-wheel__marker"></span>
          </div>
        </div>
        <ol class="cabin-wheel__options" role="list" aria-label="Домики">
          <li v-for="(cabin, index) in cabins" :key="cabin.slug">
            <button
              type="button"
              class="cabin-wheel__option"
              :aria-pressed="index === selectedIndex"
              @click="select(index)"
            >
              <span class="cabin-wheel__number" aria-hidden="true">{{ String(index + 1).padStart(2, '0') }}</span>
              <span>{{ cabin.name }}</span>
              <span class="cabin-wheel__arrow" aria-hidden="true"><UiArrow size="1.3rem" /></span>
            </button>
          </li>
        </ol>
        <p class="cabin-wheel__index">{{ selectionCount }}</p>
      </div>

      <article v-if="selectedCabin" class="cabin-choice__detail" aria-live="polite" aria-atomic="true">
        <div class="cabin-choice__media">
          <CabinPhoto
            :file-path="coverPath"
            :alt="selectedCabin.cover?.alt || selectedCabin.name"
            @unavailable="failedCoverPaths.add($event)"
          >
            <span class="media-label">{{ selectedCabin.cover?.asset_key || `cabin-${selectedCabin.slug}-cover` }}</span>
          </CabinPhoto>
          <span class="media-corner media-corner--top"></span>
          <span class="media-corner media-corner--bottom"></span>
          <span class="media-mark">ТИШЬ / 04.{{ String(selectedIndex + 1).padStart(2, '0') }}</span>
        </div>
        <div :key="selectedCabin.slug" class="cabin-choice__detail-content">
          <div class="cabin-choice__meta"><span>{{ selectedCabin.cabin_type.name }}</span><span>{{ String(selectedIndex + 1).padStart(2, '0') }} — {{ String(cabins.length).padStart(2, '0') }}</span></div>
          <h3>{{ selectedCabin.name }}</h3>
          <p>{{ selectedCabin.short_description || 'Пространство для спокойного отдыха у леса и воды.' }}</p>
          <dl class="cabin-choice__facts">
            <div><dt>Гостей</dt><dd>до {{ selectedCabin.max_guests }}</dd></div>
            <div><dt>Площадь</dt><dd>{{ selectedCabin.area_sqm ? `${selectedCabin.area_sqm} м²` : '—' }}</dd></div>
          </dl>
          <ul class="cabin-choice__amenities" aria-label="Ключевые удобства">
            <li v-for="amenity in selectedCabin.amenities.slice(0, 3)" :key="amenity.slug">{{ amenity.name }}</li>
          </ul>
          <div class="cabin-choice__price-row"><p>{{ formattedPrice }}</p><small v-if="selectedCabin.price_is_demo">цена демо</small></div>
          <Link class="cabin-choice__button" :href="selectedCabin.url">{{ cmsText(content?.cta_label, 'Подробнее') }} <UiArrow /></Link>
        </div>
      </article>
    </div>

    <div v-else class="cabin-choice__empty">
      <span class="empty-index">04</span>
      <div><h3>Домики пока не опубликованы.</h3><p>Загляните позже или оставьте заявку без выбора домика.</p></div>
    </div>
  </section>
</template>

<style scoped>
.cabin-choice { padding: clamp(5rem, 12vw, 10rem) var(--gutter); border-block-start: 1px solid var(--color-border); overflow: hidden; }
.cabin-choice__intro { max-width: var(--container-wide); margin: 0 auto clamp(3rem, 7vw, 6rem); display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(14rem, .75fr); gap: var(--space-8); align-items: end; }
.section-kicker { margin: 0 0 var(--space-6); color: var(--color-forest); font-size: .75rem; letter-spacing: .08em; }
.section-kicker span { font-size: 1.35rem; margin-right: .5rem; }
.cabin-choice h2 { margin: 0; font-size: clamp(2.8rem, 7vw, 7rem); letter-spacing: -.085em; line-height: .92; font-weight: 500; }
.cabin-choice h2 em { color: var(--color-muted); font-style: normal; }
.cabin-choice__lead { margin: 0; max-width: 25ch; color: var(--color-forest); font-size: .85rem; line-height: 1.75; }
.cabin-choice__lead span { color: var(--color-muted); }
.cabin-choice__layout { max-width: var(--container-wide); min-height: 42rem; margin: 0 auto; display: grid; grid-template-columns: minmax(0, .95fr) minmax(22rem, 1.05fr); border-block: 1px solid var(--color-border); }
.cabin-wheel { position: relative; min-height: 42rem; outline: none; border-inline-end: 1px solid var(--color-border); overflow: hidden; user-select: none; --wheel-size: min(47vw, 43rem); --wheel-edge: clamp(5rem, 17vw, 21rem); --wheel-label-start: clamp(7rem, 21vw, 26rem); }
.cabin-wheel:focus-visible { box-shadow: inset 0 0 0 2px var(--color-forest); }
.cabin-wheel__surface { position: absolute; inset: 0 auto 0 0; width: var(--wheel-edge); touch-action: pan-x pinch-zoom; }
.cabin-wheel__dial { position: absolute; pointer-events: none; width: var(--wheel-size); aspect-ratio: 1; left: calc(var(--wheel-edge) - var(--wheel-size)); top: calc(50% - var(--wheel-size) / 2); border: 1px solid color-mix(in srgb, var(--color-ink) 35%, transparent); border-radius: 50%; transition: transform 420ms cubic-bezier(.22,1,.36,1); will-change: transform; }
.cabin-wheel__dial::before { content: ''; position: absolute; inset: 12%; border: 1px solid var(--color-border); border-radius: 50%; }
.cabin-wheel__inner-ring { position: absolute; inset: 25%; border: 1px solid color-mix(in srgb, var(--color-forest) 25%, transparent); border-radius: 50%; }
.cabin-wheel__tick { position: absolute; width: 1px; height: 12px; left: calc(50% - .5px); top: -1px; transform-origin: 50% calc(var(--wheel-size) / 2 + 1px) !important; background: var(--color-border); }
.cabin-wheel__tick.is-major { height: 21px; background: var(--color-forest); }
.cabin-wheel__marker { position: absolute; width: 10px; height: 10px; top: 50%; right: -5px; border: 2px solid var(--color-paper); outline: 1px solid var(--color-forest); border-radius: 50%; background: var(--color-forest); transform: translateY(-50%); }
.cabin-wheel__hint { position: absolute; z-index: 2; left: var(--wheel-label-start); bottom: 9%; color: var(--color-muted); font-size: .7rem; line-height: 1.5; }
.cabin-wheel__options { position: absolute; z-index: 3; top: 50%; inset-inline: var(--wheel-label-start) .5rem; display: grid; gap: 1.1rem; margin: 0; padding: 0; list-style: none; transform: translateY(-50%); }
.cabin-wheel__options li { min-width: 0; }
.cabin-wheel__option { display: flex; align-items: baseline; gap: .7rem; width: max-content; max-width: 100%; min-height: 2.2rem; padding: .3rem .55rem; border: 0; background: transparent; color: var(--color-muted); opacity: .72; font-size: .82rem; font-weight: 400; text-align: start; overflow-wrap: anywhere; cursor: pointer; transform: scale(1); transform-origin: left center; transition: color 420ms cubic-bezier(.22,1,.36,1), transform 420ms cubic-bezier(.22,1,.36,1), opacity 420ms cubic-bezier(.22,1,.36,1); will-change: transform; }
.cabin-wheel__option[aria-pressed='true'] { color: var(--color-ink); opacity: 1; transform: scale(1.6); font-weight: 500; }
.cabin-wheel__option:focus-visible { outline: 2px solid var(--color-forest); outline-offset: 1px; }
.cabin-wheel__number { color: var(--color-muted); font-size: .65rem; letter-spacing: .08em; }
.cabin-wheel__arrow { color: var(--color-forest); font-size: 1.3rem; opacity: 0; transform: translateX(-.3rem); transition: opacity 420ms cubic-bezier(.22,1,.36,1), transform 420ms cubic-bezier(.22,1,.36,1); }
.cabin-wheel__option[aria-pressed='true'] .cabin-wheel__arrow { opacity: 1; transform: translateX(0); }
.cabin-wheel__index { position: absolute; left: var(--wheel-label-start); bottom: 2.2rem; margin: 0; color: var(--color-muted); font-size: .7rem; }
.cabin-choice__detail { min-width: 0; padding: 2.25rem clamp(1.5rem, 4vw, 4rem); }
.cabin-choice__detail-content { animation: cabin-enter 360ms cubic-bezier(.22,1,.36,1) both; }
.cabin-choice__media { position: relative; isolation: isolate; pointer-events: none; display: grid; place-items: center; min-height: 17rem; margin-bottom: 2rem; overflow: hidden; border: 1px solid var(--color-border); background: var(--color-paper); color: var(--color-forest); }
.cabin-choice__media::before { content: ''; width: 45%; aspect-ratio: 3 / 4; border: 1px solid color-mix(in srgb, var(--color-forest) 48%, transparent); background: linear-gradient(145deg, color-mix(in srgb, var(--color-forest) 22%, transparent), color-mix(in srgb, var(--color-surface) 78%, transparent)); clip-path: polygon(50% 0, 100% 27%, 100% 100%, 0 100%, 0 27%); }
.cabin-choice__media:has(.cabin-photo--loaded) { background: var(--color-surface); }
.cabin-choice__media:has(.cabin-photo--loaded)::before { visibility: hidden; }
.media-label { position: absolute; top: 1rem; left: 1rem; max-width: 70%; color: var(--color-muted); font-size: .6rem; letter-spacing: .06em; overflow-wrap: anywhere; }
.media-corner { position: absolute; width: 1.1rem; height: 1.1rem; border-color: var(--color-forest); }
.media-corner--top { top: 1rem; right: 1rem; border-top: 1px solid; border-right: 1px solid; }
.media-corner--bottom { bottom: 1rem; left: 1rem; border-bottom: 1px solid; border-left: 1px solid; }
.media-mark { position: absolute; right: 1rem; bottom: 1rem; color: var(--color-muted); font-size: .6rem; }
.cabin-choice__meta, .cabin-choice__price-row, .cabin-choice__facts { display: flex; justify-content: space-between; gap: 1rem; }
.cabin-choice__meta { color: var(--color-muted); font-size: .68rem; letter-spacing: .06em; text-transform: uppercase; }
.cabin-choice__detail h3 { margin: 1.4rem 0 .75rem; font-size: clamp(1.8rem, 3vw, 2.8rem); letter-spacing: -.06em; line-height: 1; }
.cabin-choice__detail-content > p { max-width: 44ch; color: var(--color-muted); font-size: .88rem; line-height: 1.7; }
.cabin-choice__facts { max-width: 20rem; margin: 2rem 0 1.5rem; padding-block: 1rem; border-block: 1px solid var(--color-border); }
.cabin-choice__facts div { display: grid; gap: .25rem; }
.cabin-choice__facts dt { color: var(--color-muted); font-size: .68rem; }
.cabin-choice__facts dd { margin: 0; font-size: 1rem; }
.cabin-choice__amenities { display: flex; flex-wrap: wrap; gap: .5rem 1rem; margin: 0 0 2rem; padding: 0; list-style: none; color: var(--color-forest); font-size: .72rem; }
.cabin-choice__amenities li::before { content: '·'; margin-right: .5rem; }
.cabin-choice__price-row { align-items: end; padding-top: 1.4rem; border-top: 1px solid var(--color-border); }
.cabin-choice__price-row p { margin: 0; font-size: 1.7rem; letter-spacing: -.04em; }
.cabin-choice__price-row small { color: var(--color-muted); font-size: .65rem; }
.cabin-choice__button { display: inline-flex; align-items: center; justify-content: space-between; gap: 2rem; min-height: 3.1rem; margin-top: 1.7rem; padding: .7rem 1.1rem; color: var(--color-light); background: var(--color-forest); text-decoration: none; }
.cabin-choice__button:hover { background: var(--color-ink); }
.cabin-choice__empty { max-width: var(--container-wide); margin: 0 auto; display: grid; grid-template-columns: auto 1fr auto; gap: 2rem; align-items: center; padding: clamp(2rem, 5vw, 4rem); border-block: 1px solid var(--color-border); background: var(--color-surface); }
.empty-index { color: var(--color-forest); font-size: .75rem; letter-spacing: .1em; }
.cabin-choice__empty h3 { margin: 0 0 .5rem; font-size: clamp(1.4rem, 3vw, 2.4rem); letter-spacing: -.06em; }
.cabin-choice__empty p { margin: 0; color: var(--color-muted); font-size: .85rem; }
@keyframes cabin-enter { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
@media (prefers-reduced-motion: reduce) { .cabin-wheel__dial, .cabin-wheel__option, .cabin-choice__detail-content { transition: none; animation: none; } .cabin-wheel__option[aria-pressed='true'] { transform: scale(1); } .cabin-wheel__arrow { transform: none; } }
@media (max-width: 68.99rem) { .cabin-choice__layout { grid-template-columns: minmax(0, 1fr) minmax(19rem, .9fr); } .cabin-wheel { --wheel-size: 36rem; --wheel-edge: 10rem; --wheel-label-start: 9rem; } }
.cabin-choice__mobile-title, .cabin-choice__mobile-index,
.cabin-choice__mobile-list { display: none; }

@media (width < 768px) {
  .cabin-choice { overflow: visible; }
  .cabin-choice__intro { display: block; }
  .cabin-choice__lead { margin-top: 1.5rem; }
  .cabin-choice__empty { grid-template-columns: auto minmax(0, 1fr); }
  .cabin-choice--with-cabins { padding-block: 3rem; }
  .cabin-choice--with-cabins .cabin-choice__intro {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: .5rem 1rem;
    margin-bottom: .75rem;
  }
  .cabin-choice--with-cabins .cabin-choice__intro h2 { font-size: 1rem; line-height: 1.5; }
  .cabin-choice__mobile-title { display: block; margin: 0; }
  .cabin-choice--with-cabins p.section-kicker, .cabin-choice--with-cabins .cabin-choice__title,
  .cabin-choice--with-cabins .cabin-choice__lead, .cabin-wheel,
  .cabin-choice__meta, .media-label, .media-mark { display: none; }
  .cabin-choice__mobile-index {
    display: block;
    margin: 0;
    color: var(--color-forest);
    font-size: .8125rem;
    font-variant-numeric: tabular-nums;
  }
  .cabin-choice__layout { display: block; min-height: 0; border-block: 0; }
  .cabin-choice__mobile-list {
    display: flex;
    gap: .5rem;
    margin: 0;
    padding: 0 0 .5rem;
    overflow-x: auto;
    overscroll-behavior-inline: contain;
    scrollbar-width: thin;
    scrollbar-color: var(--color-muted) var(--color-surface);
    list-style: none;
  }
  .cabin-choice__mobile-list li {
    display: flex;
    flex: 0 0 clamp(6.5rem, 36%, 9rem);
    min-width: 0;
  }
  .cabin-choice__mobile-option {
    width: 100%;
    min-height: 2.75rem;
    padding: .5rem .75rem;
    border: 1px solid var(--color-border);
    background: var(--color-paper);
    color: var(--color-forest);
    font-size: .875rem;
    line-height: 1.25;
    text-align: start;
    overflow-wrap: anywhere;
    cursor: pointer;
  }
  .cabin-choice__mobile-option[aria-pressed='true'] {
    border-color: var(--color-forest);
    background: var(--color-forest);
    color: var(--color-light);
  }
  .cabin-choice__mobile-option:focus-visible {
    outline: 2px solid currentColor;
    outline-offset: -4px;
  }
  .cabin-choice__detail { padding: 1rem 0 0; overflow-wrap: anywhere; }
  .cabin-choice__media {
    aspect-ratio: 4 / 3;
    min-height: 0;
    margin-bottom: 1.25rem;
    overflow: visible;
  }
  .cabin-choice__media { --cabin-photo-fit: contain; }
  .cabin-choice__detail h3 { margin: 0 0 .5rem; line-height: 1.4; }
  .cabin-choice__detail-content > p { margin: 0; font-size: 1rem; line-height: 1.5; }
  .cabin-choice__facts { flex-wrap: wrap; margin-block: 1.25rem 1rem; padding-block: .75rem; }
  .cabin-choice__amenities { margin-bottom: 1rem; }
  .cabin-choice__price-row { flex-wrap: wrap; align-items: baseline; gap: .25rem 1rem; padding-top: .75rem; }
  .cabin-choice__button { max-width: 100%; margin-top: 1rem; }
  .cabin-choice__button:focus-visible { outline: 2px solid var(--color-forest); outline-offset: 3px; }
}
</style>
