<script setup lang="ts">
import UiText from './ui-text.vue';

defineProps<{ label: string }>();
</script>

<template>
  <figure class="media-placeholder">
    <div class="media-placeholder__frame" aria-hidden="true"></div>
    <figcaption class="media-placeholder__caption">
      <UiText as="span" variant="label">{{ label }}</UiText>
      <UiText as="span" variant="label">16:9</UiText>
    </figcaption>
  </figure>
</template>

<style scoped>
.media-placeholder { background: var(--media-placeholder-background, var(--color-surface)); }

.media-placeholder__frame {
  position: relative;
  aspect-ratio: 16 / 9;
}

.media-placeholder__frame::before,
.media-placeholder__frame::after {
  position: absolute;
  inset: 50% auto auto 50%;
  inline-size: 2.75rem;
  block-size: 1px;
  background: var(--media-placeholder-ink, var(--color-forest));
  content: '';
  transform: translate(-50%, -50%);
}

.media-placeholder__frame::after { transform: translate(-50%, -50%) rotate(90deg); }

.media-placeholder__caption {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-4);
  padding: var(--space-3) var(--space-4);
  border-block-start: 1px solid var(--media-placeholder-line, var(--color-border));
  color: var(--media-placeholder-ink, var(--color-forest));
}
</style>
