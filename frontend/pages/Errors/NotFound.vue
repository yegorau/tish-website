<script setup lang="ts">
import { Link } from '@inertiajs/vue3';
import { computed } from 'vue';
import { cmsHref, cmsText, externalLinkAttrs, useCms } from '../../composables/use-cms';
import type { PageContent } from '../../types/cms';
import SiteHead from '../../components/layout/site-head.vue';
import SiteFooter from '../../components/layout/site-footer.vue';
import SiteHeader from '../../components/layout/site-header.vue';
import UiContainer from '../../components/ui/ui-container.vue';
import UiArrow from '../../components/ui/ui-arrow.vue';

const props = defineProps<{ slug: string; page_content: PageContent }>();
const { brand } = useCms();
const block = computed(() => props.page_content.not_found);
const description = computed(() => cmsText(block.value?.body) || cmsText(block.value?.subtitle)
  || (props.slug ? `Страница для «${props.slug}» не найдена или больше не опубликована.` : ''));
const primaryHref = computed(() => cmsHref(block.value?.cta_url) || '/cabins/');
const secondaryHref = computed(() => cmsHref(block.value?.secondary_cta_url) || '/');
</script>

<template>
  <SiteHead />
  <SiteHeader :links="[{ href: '/', label: 'Главная' }, { href: '/cabins/', label: 'Каталог' }]" />
  <main id="content" class="not-found">
    <UiContainer>
      <p class="not-found__code">{{ cmsText(block?.eyebrow, `404 / ${brand}`) }}</p>
      <h1>{{ cmsText(block?.title, slug ? 'Кажется, этот' : 'Страница') }}<br /><em>{{ cmsText(block?.title_continuation, slug ? 'домик исчез.' : 'не найдена.') }}</em></h1>
      <p v-if="description">{{ description }}</p>
      <div>
        <component class="not-found__button" :href="primaryHref" :is="primaryHref === '/cabins/' || primaryHref === '/' ? Link : 'a'" v-bind="externalLinkAttrs(primaryHref)">{{ cmsText(block?.cta_label, 'Вернуться в каталог') }} <UiArrow /></component>
        <component class="not-found__link" :href="secondaryHref" :is="secondaryHref === '/' || secondaryHref === '/cabins/' ? Link : 'a'" v-bind="externalLinkAttrs(secondaryHref)">{{ cmsText(block?.secondary_cta_label, 'На главную') }}</component>
      </div>
    </UiContainer>
  </main>
  <SiteFooter />
</template>

<style scoped>
.not-found { overflow-wrap: anywhere; }
.not-found__button, .not-found__link { max-inline-size: 100%; }
.not-found { min-height: 65vh; display: grid; align-items: center; padding-block: 6rem; background: var(--color-surface); } .not-found__code { margin: 0 0 2rem; color: var(--color-forest); font-size: .75rem; letter-spacing: .1em; } h1 { margin: 0; font-size: clamp(4rem, 12vw, 12rem); font-weight: 500; letter-spacing: -.1em; line-height: .87; } h1 em { color: var(--color-muted); font-style: normal; } .not-found p:not(.not-found__code) { max-width: 32ch; margin: 2rem 0; color: var(--color-muted); } .not-found__button, .not-found__link { display: inline-flex; align-items: center; min-height: 3rem; text-decoration: none; } .not-found__button { justify-content: space-between; gap: 2rem; padding: .7rem 1.1rem; color: var(--color-light); background: var(--color-forest); } .not-found__link { margin-left: 1.5rem; color: var(--color-forest); border-bottom: 1px solid currentColor; }
@media (max-width: 43.99rem) { .not-found__link { margin: 1rem 0 0; } .not-found__button, .not-found__link { display: flex; width: max-content; } }
</style>
