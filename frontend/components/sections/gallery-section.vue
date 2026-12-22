<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, useTemplateRef, watch } from 'vue';
import type { GalleryImageData } from '../../types/gallery';
import UiContainer from '../ui/ui-container.vue';
import UiText from '../ui/ui-text.vue';
import GalleryMedia from './gallery-media.vue';

const props = defineProps<{ images: GalleryImageData[] }>();
const section = useTemplateRef<HTMLElement>('section');
const dialog = useTemplateRef<HTMLDialogElement>('dialog');
const closeButton = useTemplateRef<HTMLButtonElement>('closeButton');
const activeId = ref<number>();
const activeIndex = computed(() => props.images.findIndex(({ id }) => id === activeId.value));
const activeImage = computed(() => props.images[activeIndex.value]);
let opener: HTMLElement | undefined;
let scrollStyle: string | undefined;
let touchStart: { id: number; x: number; y: number } | undefined;
let observer: IntersectionObserver | undefined;

function observeFrames() {
  section.value?.querySelectorAll('[data-gallery-frame]:not(.gallery__revealed)').forEach((frame) => {
    observer?.observe(frame);
  });
}

onMounted(() => {
  if (typeof IntersectionObserver !== 'function') return;
  observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('gallery__revealed');
      observer?.unobserve(entry.target);
    }
  }, { threshold: 0.12 });
  observeFrames();
});

watch(() => props.images, () => {
  if (activeId.value !== undefined && !activeImage.value) close();
  observer?.disconnect();
  observeFrames();
}, { flush: 'post' });

function open(image: GalleryImageData, event: MouseEvent) {
  if (!dialog.value || dialog.value.open || !(event.currentTarget instanceof HTMLElement)) return;
  opener = event.currentTarget;
  activeId.value = image.id;
  dialog.value.showModal();
  closeButton.value?.focus({ preventScroll: true });
  scrollStyle = document.documentElement.style.overflow;
  document.documentElement.style.overflow = 'hidden';
}

function resetViewer(restoreFocus = true) {
  if (scrollStyle !== undefined) document.documentElement.style.overflow = scrollStyle;
  scrollStyle = undefined;
  activeId.value = undefined;
  touchStart = undefined;
  if (restoreFocus) opener?.focus({ preventScroll: true });
  opener = undefined;
}

function close() {
  dialog.value?.close();
  resetViewer();
}

onBeforeUnmount(() => {
  observer?.disconnect();
  dialog.value?.close();
  resetViewer(false);
});

function step(direction: number) {
  const count = props.images.length;
  if (activeIndex.value < 0 || count < 2) return;
  activeId.value = props.images[(activeIndex.value + direction + count) % count]?.id;
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
    event.preventDefault();
    step(event.key === 'ArrowLeft' ? -1 : 1);
  } else if (event.key === 'Tab') {
    const controls = dialog.value?.querySelectorAll<HTMLButtonElement>('button');
    if (!controls?.length) return;
    const first = controls[0];
    const last = controls[controls.length - 1];
    const boundary = event.shiftKey ? first : last;
    if (document.activeElement !== boundary) return;
    event.preventDefault();
    (event.shiftKey ? last : first)?.focus();
  }
}

function startSwipe(event: TouchEvent) {
  const touch = event.touches.length === 1 ? event.touches[0] : undefined;
  touchStart = touch && { id: touch.identifier, x: touch.clientX, y: touch.clientY };
}

function endSwipe(event: TouchEvent) {
  const start = touchStart;
  touchStart = undefined;
  if (!start || event.touches.length) return;
  const touch = Array.from(event.changedTouches).find(({ identifier }) => identifier === start.id);
  if (!touch) return;
  const x = touch.clientX - start.x;
  const y = touch.clientY - start.y;
  if (Math.abs(x) >= 48 && Math.abs(x) > Math.abs(y) * 1.5) step(x < 0 ? 1 : -1);
}
</script>

<template>
  <section v-if="images.length" id="gallery" ref="section" class="gallery" aria-labelledby="gallery-title">
    <UiContainer>
      <UiText variant="label" class="gallery__label">07 / ГАЛЕРЕЯ</UiText>
      <header class="gallery__intro">
        <h2 id="gallery-title">Моменты, которые остаются.</h2>
        <UiText class="gallery__lead" tone="secondary">
          Свет в окнах. Тишина леса. Утро у воды. Здесь у каждого момента есть своё место.
        </UiText>
      </header>

      <ul class="gallery__grid" role="list">
        <li v-for="image in images" :key="image.id" class="gallery__item" :class="`gallery__item--${image.layout_variant}`">
          <div class="gallery__frame">
            <GalleryMedia :image="image" data-gallery-frame />
            <button
              type="button"
              class="gallery__open"
              :aria-label="`Открыть кадр: ${image.title}`"
              aria-haspopup="dialog"
              @click="open(image, $event)"
            >
              <span aria-hidden="true">↗</span>
            </button>
          </div>
          <p class="gallery__title">{{ image.title }}</p>
        </li>
      </ul>

      <Teleport to="body">
        <dialog
          ref="dialog"
          class="viewer"
          data-tone="dark"
          aria-label="Просмотр галереи"
          @cancel.prevent="close"
          @keydown="handleKeydown"
        >
          <div class="viewer__bar">
            <UiText variant="label" tone="secondary">07 / ГАЛЕРЕЯ</UiText>
            <button ref="closeButton" type="button" class="viewer__control" aria-label="Закрыть галерею" autofocus @click="close">
              <span aria-hidden="true">×</span>
            </button>
          </div>
          <div
            class="viewer__stage"
            @touchstart.passive="startSwipe"
            @touchend.passive="endSwipe"
            @touchcancel="touchStart = undefined"
          >
            <GalleryMedia v-if="activeImage" :key="activeImage.id" :image="activeImage" expanded />
          </div>
          <div class="viewer__footer">
            <div v-if="activeImage" class="viewer__caption" role="status">
              <UiText variant="label" tone="secondary">Кадр {{ activeIndex + 1 }} / {{ images.length }}</UiText>
              <p class="viewer__title">{{ activeImage.title }}</p>
              <UiText v-if="activeImage.caption" tone="secondary">{{ activeImage.caption }}</UiText>
            </div>
            <div v-if="images.length > 1" class="viewer__nav" role="group" aria-label="Навигация по кадрам">
              <button type="button" class="viewer__control" aria-label="Предыдущий кадр" @click="step(-1)">
                <span aria-hidden="true">←</span>
              </button>
              <button type="button" class="viewer__control" aria-label="Следующий кадр" @click="step(1)">
                <span aria-hidden="true">→</span>
              </button>
            </div>
          </div>
        </dialog>
      </Teleport>
    </UiContainer>
  </section>
</template>

<style scoped>
@reference '../../style.css';

.gallery {
  padding-block: var(--section-space);
  background: var(--color-surface);
}

.gallery__label {
  padding-block-end: var(--space-4);
  border-block-end: 1px solid var(--ui-line);
  color: var(--color-forest);
}

.gallery__intro {
  display: grid;
  gap: var(--space-6);
  margin-block: var(--space-8) var(--space-12);
}

.gallery__intro h2 {
  max-inline-size: 15ch;
  font-size: var(--type-display);
  font-weight: 500;
  letter-spacing: -0.06em;
  line-height: 1.03;
  text-wrap: balance;
}

.gallery__lead { max-inline-size: 32ch; text-wrap: pretty; }

.gallery__grid {
  display: grid;
  align-items: start;
  gap: var(--space-8);
}

.gallery__item { min-inline-size: 0; }
.gallery__frame { position: relative; --media-placeholder-background: var(--color-paper); }
.gallery__item--portrait .gallery__frame {
  --media-placeholder-background: color-mix(in srgb, var(--color-paper), var(--color-forest) 12%);
}

.gallery__title {
  margin-block-start: var(--space-3);
  color: var(--color-forest);
  font-size: var(--type-label);
  font-weight: 500;
  overflow-wrap: anywhere;
}

.gallery__open {
  position: absolute;
  inset: 0;
  display: flex;
  justify-content: flex-end;
  align-items: flex-start;
  padding: var(--space-3);
  cursor: zoom-in;
}

.gallery__open span, .viewer__control {
  display: grid;
  place-items: center;
  inline-size: 2.75rem;
  block-size: 2.75rem;
  line-height: 1;
  font-size: 1.4rem;
}

.gallery__open span { background: var(--color-paper); color: var(--color-forest); }

@media (hover: hover) and (pointer: fine) {
  .gallery__open:hover span { background: var(--color-forest); color: var(--color-light); }
  .viewer__control:hover { background: var(--color-forest); }
}

@media (width >= theme(--breakpoint-tablet)) {
  .gallery__intro {
    grid-template-columns: 2fr 1fr;
    align-items: end;
    margin-block: var(--space-12) var(--space-16);
  }

  .gallery__grid {
    grid-template-columns: repeat(12, minmax(0, 1fr));
    gap: var(--space-12) var(--space-6);
    align-items: end;
  }

  .gallery__item--wide { grid-column: span 8; }
  .gallery__item--portrait { grid-column: span 4; }
  .gallery__item--standard { grid-column: span 6; }
  .gallery__item:only-child { grid-column: 1 / -1; }
  .gallery__item--portrait:only-child { grid-column: 1 / span 5; }
  .gallery__item--standard:only-child { grid-column: 1 / span 8; }
}

@media (width >= theme(--breakpoint-desktop)) {
  .gallery__grid { gap: var(--space-16) var(--space-8); }
}

@media (prefers-reduced-motion: no-preference) {
  .gallery__revealed { animation: gallery-reveal 640ms cubic-bezier(.23, 1, .32, 1); }
  .gallery__frame:focus-within .gallery__revealed { animation: none; }
  @keyframes gallery-reveal { from { opacity: .45; transform: translateY(.5rem); } }
}

.viewer {
  position: fixed;
  inset: 0;
  inline-size: 100%;
  block-size: 100%;
  max-inline-size: none;
  max-block-size: none;
  padding: max(var(--space-3), env(safe-area-inset-top)) max(var(--gutter), env(safe-area-inset-right))
    max(var(--space-4), env(safe-area-inset-bottom)) max(var(--gutter), env(safe-area-inset-left));
  overflow: auto;
  overscroll-behavior: contain;
}

.viewer[open] {
  display: grid;
  grid-template-rows: auto minmax(min(22dvh, 8rem), 1fr) auto;
  gap: var(--space-3);
}

.viewer__bar, .viewer__footer { display: flex; justify-content: space-between; gap: var(--space-4); }
.viewer__bar { align-items: center; }
.viewer__footer { align-items: flex-start; }
.viewer__stage {
  display: grid;
  place-items: center;
  container-type: size;
  touch-action: pan-y pinch-zoom;
  --media-placeholder-background: color-mix(in srgb, var(--color-dark), var(--color-forest) 45%);
  --media-placeholder-ink: var(--ui-secondary);
  --media-placeholder-line: var(--ui-line);
}

.viewer__stage > :deep(.gallery-media) { inline-size: min(100cqw, 100cqh * var(--gallery-ratio)); }
.viewer__stage > :deep(.gallery-media:has(img)) { inline-size: 100%; block-size: 100%; background: none; }
.viewer__stage :deep(img) { object-fit: contain; }
.viewer__caption { max-inline-size: 58ch; overflow-wrap: anywhere; }
.viewer__title { font-weight: 500; margin-block: var(--space-1); }
.viewer__nav { display: flex; gap: var(--space-2); flex-shrink: 0; }
.viewer__control { border: 1px solid var(--ui-line); cursor: pointer; }

@media (width < theme(--breakpoint-tablet)) {
  .viewer__footer { flex-direction: column; }
  .viewer__nav { align-self: flex-end; }
}
</style>
