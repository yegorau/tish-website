<script setup lang="ts">
defineProps<{ decorative?: boolean }>();
</script>

<template>
  <hr class="ui-divider" :aria-hidden="decorative || undefined" />
</template>

<style scoped>
.ui-divider { border: 0; border-block-start: 1px solid var(--ui-line); }
</style>
