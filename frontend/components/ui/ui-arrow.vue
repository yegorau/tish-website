<script setup lang="ts">
withDefaults(defineProps<{
  size?: string;
}>(), { size: '1em' });
</script>

<template>
  <svg
    class="ui-arrow"
    :style="{ inlineSize: size, blockSize: size }"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.5"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
  >
    <path d="M7 17 17 7M8 7h9v9" />
  </svg>
</template>

<style scoped>
.ui-arrow {
  display: inline-block;
  flex-shrink: 0;
  vertical-align: -0.12em;
}
</style>
