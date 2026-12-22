<script setup lang="ts">
import { Link } from '@inertiajs/vue3';

withDefaults(defineProps<{
  href: string;
  inertia?: boolean;
  variant?: 'text' | 'plain';
}>(), { variant: 'text' });
</script>

<template>
  <component :is="inertia ? Link : 'a'" :href="href" class="ui-link" :class="`ui-link--${variant}`">
    <slot />
  </component>
</template>

<style scoped>
.ui-link {
  color: inherit;
  font-weight: 500;
  text-underline-offset: 0.25em;
  text-decoration-thickness: 1px;
}

.ui-link--text { text-decoration-line: underline; }

@media (hover: hover) and (pointer: fine) {
  .ui-link--text:hover { text-decoration-thickness: 2px; }
  .ui-link--plain:hover { text-decoration-line: underline; }
}
</style>
