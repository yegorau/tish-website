<script setup lang="ts">
import { Head, Link } from '@inertiajs/vue3';
import SiteFooter from '../../components/layout/site-footer.vue';
import SiteHeader from '../../components/layout/site-header.vue';
import UiContainer from '../../components/ui/ui-container.vue';

defineProps<{ slug: string }>();
</script>

<template>
  <Head title="Страница не найдена — ТИШЬ" />
  <SiteHeader :links="[{ href: '/', label: 'Главная' }, { href: '/cabins/', label: 'Каталог' }]" />
  <main id="content" class="not-found"><UiContainer><p class="not-found__code">404 / ТИШЬ</p><h1 v-if="slug">Кажется, этот<br /><em>домик исчез.</em></h1><h1 v-else>Страница<br /><em>не найдена.</em></h1><p v-if="slug">Страница для «{{ slug }}» не найдена или больше не опубликована.</p><div><Link class="not-found__button" href="/cabins/">Вернуться в каталог <span aria-hidden="true">↗</span></Link><Link class="not-found__link" href="/">На главную</Link></div></UiContainer></main>
  <SiteFooter />
</template>

<style scoped>
.not-found { min-height: 65vh; display: grid; align-items: center; padding-block: 6rem; background: var(--color-surface); } .not-found__code { margin: 0 0 2rem; color: var(--color-forest); font-size: .75rem; letter-spacing: .1em; } h1 { margin: 0; font-size: clamp(4rem, 12vw, 12rem); font-weight: 500; letter-spacing: -.1em; line-height: .87; } h1 em { color: var(--color-muted); font-style: normal; } .not-found p:not(.not-found__code) { max-width: 32ch; margin: 2rem 0; color: var(--color-muted); } .not-found__button, .not-found__link { display: inline-flex; align-items: center; min-height: 3rem; text-decoration: none; } .not-found__button { justify-content: space-between; gap: 2rem; padding: .7rem 1.1rem; color: var(--color-light); background: var(--color-forest); } .not-found__link { margin-left: 1.5rem; color: var(--color-forest); border-bottom: 1px solid currentColor; }
@media (max-width: 43.99rem) { .not-found__link { margin: 1rem 0 0; } .not-found__button, .not-found__link { display: flex; width: max-content; } }
</style>
