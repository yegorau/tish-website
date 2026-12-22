<script setup lang="ts">
withDefaults(defineProps<{
  as?: 'div' | 'section' | 'article' | 'nav';
  size?: 'wide' | 'reading';
}>(), { as: 'div', size: 'wide' });
</script>

<template>
  <component :is="as" class="ui-container" :class="`ui-container--${size}`"><slot /></component>
</template>

<style scoped>
.ui-container {
  inline-size: 100%;
  margin-inline: auto;
  padding-inline: var(--gutter);
}

.ui-container--wide { max-inline-size: var(--container-wide); }
.ui-container--reading { max-inline-size: var(--container-reading); }
</style>
