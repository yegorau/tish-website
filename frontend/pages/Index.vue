<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue';
import { Head } from '@inertiajs/vue3';
import SiteFooter from '../components/layout/site-footer.vue';
import SiteHeader from '../components/layout/site-header.vue';

import UiContainer from '../components/ui/ui-container.vue';
import CabinWheel from '../components/cabins/cabin-wheel.vue';
import AboutSection from '../components/sections/about-section.vue';
import ScenariosSection from '../components/sections/scenarios-section.vue';
import ServicesSection from '../components/sections/services-section.vue';
import type { CabinCardData, ScenarioListData, ServiceData } from '../types/cabins';

const props = defineProps<{
  cabins?: CabinCardData[];
  scenarios?: ScenarioListData[];
  services?: ServiceData[];
}>();

const progress = ref(0);
let frame = 0;

function updateProgress() {
  frame = 0;
  const section = document.querySelector<HTMLElement>('.hero');
  if (!section) return;
  const range = section.offsetHeight - window.innerHeight;
  progress.value = range > 0 ? Math.min(1, Math.max(0, -section.getBoundingClientRect().top / range)) : 0;
}
function onScroll() {
  if (!frame) frame = requestAnimationFrame(updateProgress);
}
onMounted(() => {
  updateProgress();
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
});
onUnmounted(() => {
  window.removeEventListener('scroll', onScroll);
  window.removeEventListener('resize', onScroll);
  if (frame) cancelAnimationFrame(frame);
});

const sceneStyle = computed(() => ({ '--progress': progress.value }));
const cabinStyle = computed(() => ({ '--cabin-shift': `${progress.value * 5}vw`, '--cabin-scale': 1 + progress.value * 0.08 }));
const branchStyle = computed(() => ({ '--branch-shift': `${progress.value * -8}vw`, '--branch-rotate': `${-10 + progress.value * 8}deg` }));
</script>

<template>
  <Head title="ТИШЬ — Архитектура тишины">
    <meta head-key="description" name="description" content="Архитектурные дома у леса и озера. Исчезнуть из шума. Остаться в тишине." />
  </Head>

  <SiteHeader :links="[{ href: '#cabins', label: 'Домики' }, { href: '#territory', label: 'Территория' }]" />
  <main id="content">
    <section class="hero" aria-labelledby="hero-title">
      <div class="hero__sticky" :style="sceneStyle">
        <div class="hero__grid-lines" aria-hidden="true"></div>
        <UiContainer class="hero__scene">
          <div class="hero__intro">
            <p class="hero__eyebrow">Архитектура тишины <span>— 01</span></p>
            <h1 id="hero-title">ТИШЬ</h1>
            <p class="hero__descriptor">Архитектурные дома<br />у леса и озера</p>
          </div>

          <div class="hero__object hero__object--cabin" :style="cabinStyle" role="img" aria-label="Домик А-фрейм с тёплым светом в окнах">
            <span>hero-cabin-object</span>
          </div>
          <div class="hero__object hero__object--branch" :style="branchStyle" role="img" aria-label="Ветка хвойного дерева"><span>hero-pine-branch</span></div>
          <div class="hero__object hero__object--stone" role="img" aria-label="Камень"><span>hero-stone-object</span></div>
          <div class="hero__object hero__object--water" aria-hidden="true"><span>hero-water-plane</span></div>

          <div class="hero__message">
            <p>Исчезнуть из шума.<br /><em>Остаться в тишине.</em></p>
            <div class="hero__actions">
              <a class="hero__button" href="#cabins">Выбрать домик</a>
              <a class="hero__text-link" href="#territory">Смотреть территорию <span aria-hidden="true">↗</span></a>
            </div>
          </div>
          <p class="hero__scroll-note">Прокрутите, чтобы войти<br />в пространство <span aria-hidden="true">↓</span></p>
        </UiContainer>
      </div>
    </section>

    <div id="cabins">
      <CabinWheel :cabins="cabins ?? []" />
    </div>
    <AboutSection />
    <ScenariosSection :scenarios="props.scenarios ?? []" />
    <ServicesSection :services="props.services ?? []" />
    <section id="territory" class="territory" data-tone="dark" aria-labelledby="territory-title">
      <UiContainer>
        <p class="teaser__eyebrow">За порогом</p>
        <h2 id="territory-title">Лес. Вода.<br />Медленный день.</h2>
        <p>Схема территории и маршруты к озеру появятся здесь на следующем этапе.</p>
      </UiContainer>
    </section>
  </main>
  <SiteFooter />
</template>

<style scoped>
@reference '../style.css';

.hero { min-height: 230svh; background: var(--color-paper); }
.hero__sticky { position: sticky; top: 0; height: 100svh; overflow: hidden; isolation: isolate; }
.hero__grid-lines { position: absolute; inset: 0; pointer-events: none; background: linear-gradient(90deg, transparent calc(50% - 0.5px), color-mix(in srgb, var(--color-forest) 18%, transparent) 50%, transparent calc(50% + 0.5px)); opacity: .5; }
.hero__scene { position: relative; height: 100%; }
.hero__intro { position: absolute; z-index: 3; inset: 13vh auto auto var(--gutter); }
.hero__eyebrow, .teaser__eyebrow { margin: 0 0 var(--space-4); color: var(--color-forest); font-size: var(--type-label); font-weight: 500; letter-spacing: .06em; }
.hero__eyebrow span { color: var(--color-muted); margin-inline-start: 1rem; }
h1 { margin: 0; font-size: clamp(5.5rem, 21vw, 19rem); font-weight: 800; letter-spacing: -.105em; line-height: .72; }
.hero__descriptor { margin: 2.5rem 0 0 0.5rem; color: var(--color-forest); font-size: .9rem; line-height: 1.35; }
.hero__object { position: absolute; display: grid; place-items: center; border: 1px solid color-mix(in srgb, var(--color-forest) 48%, transparent); color: color-mix(in srgb, var(--color-forest) 66%, transparent); font-size: .63rem; letter-spacing: .05em; text-transform: uppercase; transition: transform 120ms linear; }
.hero__object span { padding: .35rem; background: var(--color-paper); }
.hero__object--cabin { z-index: 2; right: 13%; top: 20%; width: min(36vw, 31rem); aspect-ratio: 3 / 4; background: linear-gradient(145deg, color-mix(in srgb, var(--color-forest) 22%, transparent), color-mix(in srgb, var(--color-surface) 68%, transparent)); transform: translateX(var(--cabin-shift)) scale(var(--cabin-scale)); }
.hero__object--cabin::before { content: ''; position: absolute; inset: 12% 11%; border: 1px solid color-mix(in srgb, var(--color-forest) 35%, transparent); background: linear-gradient(135deg, transparent 48%, color-mix(in srgb, var(--color-forest) 32%, transparent) 49% 51%, transparent 52%); }
.hero__object--branch { z-index: 4; left: -2%; bottom: 6%; width: min(30vw, 22rem); aspect-ratio: 1; border-radius: 50%; transform: translateX(var(--branch-shift)) rotate(var(--branch-rotate)); background: repeating-linear-gradient(30deg, transparent 0 14px, color-mix(in srgb, var(--color-forest) 22%, transparent) 15px 17px); }
.hero__object--stone { z-index: 3; right: 25%; bottom: 10%; width: clamp(5rem, 10vw, 9rem); aspect-ratio: 1.2; border-radius: 47% 53% 42% 58%; background: color-mix(in srgb, var(--color-forest) 24%, var(--color-paper)); }
.hero__object--water { inset: auto 0 0; z-index: -1; height: 28%; border: 0; border-top: 1px solid color-mix(in srgb, var(--color-forest) 25%, transparent); background: repeating-linear-gradient(0deg, transparent 0 24px, color-mix(in srgb, var(--color-forest) 14%, transparent) 25px 26px); opacity: calc(.45 + var(--progress) * .35); }
.hero__message { position: absolute; z-index: 5; left: var(--gutter); bottom: 12vh; opacity: clamp(0, calc((var(--progress) - .2) * 2.8), 1); transform: translateY(calc((1 - clamp(0, var(--progress) * 3, 1)) * 1rem)); }
.hero__message p { margin: 0; font-size: clamp(1.8rem, 4vw, 4.5rem); font-weight: 500; letter-spacing: -.06em; line-height: .98; }
.hero__message em { color: var(--color-forest); font-style: normal; }
.hero__actions { display: flex; align-items: center; gap: var(--space-6); margin-top: var(--space-8); }
.hero__actions a { color: inherit; text-decoration: none; }
.hero__button { display: inline-flex; align-items: center; justify-content: center; min-height: 3rem; padding: .5rem 1.5rem; color: var(--color-light) !important; background: var(--color-forest); }
.hero__text-link { min-height: 3rem; display: inline-flex; align-items: center; gap: .75rem; border-bottom: 1px solid var(--color-forest); }
.hero__scroll-note { position: absolute; right: var(--gutter); bottom: 8vh; color: var(--color-muted); font-size: .75rem; line-height: 1.4; text-align: right; }
.teaser, .territory { padding-block: clamp(6rem, 15vw, 13rem); }
.teaser h2, .territory h2 { margin: 0 0 var(--space-6); max-width: 12ch; font-size: clamp(2.75rem, 7vw, 7rem); letter-spacing: -.08em; line-height: .92; }
.teaser p:not(.teaser__eyebrow), .territory p:not(.teaser__eyebrow) { max-width: 34ch; color: var(--color-muted); }
.teaser__link { display: inline-flex; margin-top: var(--space-8); color: var(--color-forest); text-decoration: none; border-bottom: 1px solid currentColor; padding-bottom: .4rem; }
.territory { background: var(--color-dark); color: var(--color-light); }
.territory .teaser__eyebrow { color: var(--color-border); }
.territory p:not(.teaser__eyebrow) { color: var(--color-border); }
@media (max-width: 43.99rem) {
  .hero { min-height: 180svh; }
  .hero__intro { inset-block-start: 12vh; }
  h1 { font-size: clamp(5rem, 25vw, 9rem); }
  .hero__descriptor { margin-top: 1.75rem; }
  .hero__object--cabin { top: 35%; right: 7%; width: 68vw; }
  .hero__object--branch { left: -16%; bottom: 18%; width: 48vw; }
  .hero__object--stone { right: 10%; bottom: 20%; }
  .hero__message { left: var(--gutter); right: var(--gutter); bottom: 14vh; }
  .hero__message p { font-size: clamp(2rem, 10vw, 3.5rem); }
  .hero__actions { align-items: flex-start; flex-direction: column; gap: var(--space-4); }
  .hero__scroll-note { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  .hero__object, .hero__message { transition: none; transform: none; }
  .hero__message { opacity: 1; }
}
</style>
