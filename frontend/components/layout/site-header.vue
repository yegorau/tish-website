<script setup lang="ts">
import { computed, ref, useTemplateRef } from 'vue';
import { cmsHref, useCms } from '../../composables/use-cms';
import UiButton from '../ui/ui-button.vue';
import UiContainer from '../ui/ui-container.vue';
import UiLink from '../ui/ui-link.vue';

defineProps<{
  links: readonly { label: string; href: string }[];
  overHero?: boolean;
}>();

const { site, brand } = useCms();
const logo = computed(() => cmsHref(site.value?.logo_url));
const failedLogo = ref('');
const menuOpen = ref(false);
const menuToggle = useTemplateRef<InstanceType<typeof UiButton>>('menuToggle');

function closeOnEscape(event: KeyboardEvent) {
  if (!menuOpen.value || !menuToggle.value?.$el.getClientRects().length) return;
  event.preventDefault();
  menuOpen.value = false;
  menuToggle.value.$el.focus();
}
</script>

<template>
  <header id="top" class="site-header" :class="{ 'site-header--over-hero': overHero }" @keydown.esc="closeOnEscape">
    <UiContainer class="site-header__inner">
      <UiLink class="site-header__skip" href="#content">К содержанию</UiLink>
      <UiLink class="site-header__brand" href="/" inertia variant="plain" :aria-label="`${brand} — главная`">
        <img v-if="logo && logo !== failedLogo" :src="logo" width="128" height="44" alt="" @error="failedLogo = logo" />
        <span v-else>{{ brand }}</span>
      </UiLink>
      <UiButton
        ref="menuToggle"
        class="site-header__toggle"
        variant="outline"
        aria-controls="site-navigation"
        :aria-expanded="menuOpen"
        @click="menuOpen = !menuOpen"
      >
        {{ menuOpen ? 'Закрыть' : 'Меню' }}
        <span aria-hidden="true">{{ menuOpen ? '−' : '+' }}</span>
      </UiButton>
      <nav id="site-navigation" class="site-header__nav" :class="{ 'is-open': menuOpen }" aria-label="Основная навигация">
        <ul>
          <li v-for="link in links" :key="link.href">
            <UiLink :href="link.href" :inertia="!link.href.startsWith('#')" variant="plain" @click="menuOpen = false">{{ link.label }}</UiLink>
          </li>
        </ul>
      </nav>
    </UiContainer>
  </header>
</template>

<style scoped>
@reference '../../style.css';
.site-header { border-block-end: 1px solid var(--ui-line); }

.site-header--over-hero {
  position: absolute;
  z-index: 2;
  inset: 0 0 auto;
  border-color: color-mix(in srgb, var(--color-ink) 14%, transparent);
  background: color-mix(in srgb, var(--color-paper) 72%, transparent);
  backdrop-filter: blur(8px);
}

.site-header__inner {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  min-block-size: 4.5rem;
}

.site-header__skip:not(:focus) {
  position: absolute;
  inline-size: 1px;
  block-size: 1px;
  clip-path: inset(50%);
  overflow: hidden;
  white-space: nowrap;
}

.site-header__skip:focus {
  position: absolute;
  z-index: 1;
  inset-block-start: var(--space-3);
  inset-inline-start: var(--gutter);
  padding: var(--space-3) var(--space-4);
  background: var(--color-light);
}

.site-header__brand {
  justify-self: start;
  display: inline-flex;
  align-items: center;
  min-block-size: 2.75rem;
  font-size: 1.75rem;
  font-weight: 800;
  letter-spacing: -0.07em;
  line-height: 1;
  max-inline-size: 100%;
  min-inline-size: 0;
}

.site-header__brand span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.site-header__brand img { max-inline-size: 100%; block-size: 2.75rem; object-fit: contain; object-position: left center; }

.site-header__toggle {
  min-block-size: 2.75rem;
  gap: var(--space-3);
  padding-inline: var(--space-3);
}

.site-header__nav { display: none; }

.site-header__nav.is-open {
  display: block;
  grid-column: 1 / -1;
  padding-block: var(--space-2) var(--space-4);
  border-block-start: 1px solid var(--ui-line);
}

.site-header__nav a {
  display: flex;
  align-items: center;
  min-block-size: 2.75rem;
  font-size: 0.875rem;
}

@media (width >= theme(--breakpoint-tablet)) {
  .site-header__inner { min-block-size: 5rem; }
  .site-header__toggle { display: none; }
  .site-header__nav,
  .site-header__nav.is-open { display: block; grid-column: auto; padding: 0; border: 0; }
  .site-header__nav ul { display: flex; flex-wrap: wrap; gap: var(--space-2) var(--space-8); }
}
</style>
