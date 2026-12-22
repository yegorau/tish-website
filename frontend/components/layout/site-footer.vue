<script setup lang="ts">
import UiContainer from '../ui/ui-container.vue';
import UiDivider from '../ui/ui-divider.vue';
import UiLink from '../ui/ui-link.vue';
import UiText from '../ui/ui-text.vue';
</script>

<template>
  <footer class="site-footer" data-tone="dark">
    <UiContainer>
      <div class="site-footer__main">
        <div>
          <UiText as="span" variant="display" class="site-footer__brand">ТИШЬ</UiText>
          <UiText tone="secondary">Архитектурные дома у леса и озера</UiText>
        </div>
        <UiLink href="#top" class="site-footer__back">К началу <span aria-hidden="true">↑</span></UiLink>
      </div>
      <UiDivider decorative />
      <div class="site-footer__notes">
        <UiText variant="label" tone="secondary">Ленинградская область</UiText>
        <UiText variant="label" tone="secondary">Демонстрационный проект</UiText>
      </div>
    </UiContainer>
  </footer>
</template>

<style scoped>
.site-footer { padding-block-start: var(--section-space); }

.site-footer__main {
  display: flex;
  justify-content: space-between;
  align-items: end;
  flex-wrap: wrap;
  gap: var(--space-6) var(--space-12);
  padding-block-end: var(--space-12);
}

.site-footer__brand { display: block; margin-block-end: var(--space-4); }

.site-footer__back {
  display: inline-flex;
  align-items: center;
  gap: var(--space-3);
  min-block-size: 2.75rem;
}

.site-footer__notes {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-8);
  padding-block: var(--space-6);
}
</style>
