<script setup lang="ts">
withDefaults(defineProps<{
  as?: 'p' | 'span' | 'h1' | 'h2' | 'h3' | 'h4' | 'h5' | 'h6';
  variant?: 'display' | 'title' | 'subtitle' | 'body' | 'label';
  tone?: 'default' | 'secondary';
}>(), { as: 'p', variant: 'body', tone: 'default' });
</script>

<template>
  <component :is="as" :class="[`ui-text--${variant}`, `ui-text--${tone}`]"><slot /></component>
</template>

<style scoped>
.ui-text--secondary { color: var(--ui-secondary); }

.ui-text--display,
.ui-text--title,
.ui-text--subtitle { text-wrap: balance; }

.ui-text--display {
  font: 800 var(--type-display) / 1.02 var(--font-sans);
  letter-spacing: -0.055em;
}

.ui-text--title {
  font: 500 var(--type-title) / 1.12 var(--font-sans);
  letter-spacing: -0.045em;
}

.ui-text--subtitle {
  font: 500 var(--type-subtitle) / 1.25 var(--font-sans);
  letter-spacing: -0.02em;
}

.ui-text--body {
  max-inline-size: 65ch;
  font-size: var(--type-body);
  line-height: 1.6;
  text-wrap: pretty;
}

.ui-text--label {
  font-size: var(--type-label);
  font-weight: 500;
  line-height: 1.45;
  letter-spacing: 0.02em;
}
</style>
