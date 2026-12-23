<script setup lang="ts">
import { computed, ref, watch } from 'vue';

const props = defineProps<{
  filePath?: string;
  alt: string;
}>();
const emit = defineEmits<{ unavailable: [filePath: string] }>();
const loaded = ref(false);
const failed = ref(false);
const src = computed(() => {
  const path = props.filePath?.trim();
  return path ? `/${path.replace(/^\/+/, '')}` : '';
});

watch(src, () => {
  loaded.value = false;
  failed.value = false;
});

function onError() {
  failed.value = true;
  if (props.filePath) emit('unavailable', props.filePath);
}
</script>

<template>
  <slot v-if="!loaded" />
  <img
    v-if="src && !failed"
    :key="src"
    class="cabin-photo"
    :class="{ 'cabin-photo--loaded': loaded }"
    :src="src"
    :alt="alt"
    loading="lazy"
    decoding="async"
    draggable="false"
    @load="loaded = true"
    @error="onError"
  />
</template>

<style scoped>
.cabin-photo {
  position: absolute;
  inset: 0;
  display: block;
  width: 100%;
  height: 100%;
  object-fit: var(--cabin-photo-fit, cover);
  object-position: center;
  visibility: hidden;
}

.cabin-photo--loaded { visibility: visible; }
</style>
