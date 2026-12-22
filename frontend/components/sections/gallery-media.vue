<script setup lang="ts">
import { computed, ref } from 'vue';
import type { GalleryImageData } from '../../types/gallery';
import UiMediaPlaceholder from '../ui/ui-media-placeholder.vue';

const props = defineProps<{ image: GalleryImageData; expanded?: boolean }>();
const failedSrc = ref('');
const source = computed(() => {
  const path = props.image.image_path.trim();
  if (!path || path.startsWith('//') || /[:\\\x00-\x1f]/.test(path)) return '';
  return path.startsWith('/') ? path : `/${path}`;
});
</script>

<template>
  <div class="gallery-media" :class="`gallery-media--${image.layout_variant}`">
    <img
      v-if="source && source !== failedSrc"
      :src="source"
      :alt="image.alt_text || image.title"
      :loading="expanded ? 'eager' : 'lazy'"
      decoding="async"
      draggable="false"
      @error="failedSrc = source"
    />
    <UiMediaPlaceholder
      v-else
      :label="image.image_key"
      role="img"
      :aria-label="`Медиазаглушка: ${image.alt_text || image.title}`"
    />
  </div>
</template>

<style scoped>
.gallery-media {
  --gallery-ratio: 4 / 3;
  --gallery-ratio-label: '4:3';
  display: grid;
  min-inline-size: 0;
  min-block-size: 0;
  aspect-ratio: var(--gallery-ratio);
  overflow: hidden;
  background: var(--media-placeholder-background, var(--color-surface));
}

.gallery-media--wide { --gallery-ratio: 16 / 9; --gallery-ratio-label: '16:9'; }
.gallery-media--portrait { --gallery-ratio: 3 / 4; --gallery-ratio-label: '3:4'; }

.gallery-media > * { grid-area: 1 / 1; min-block-size: 0; min-inline-size: 0; }
.gallery-media img { inline-size: 100%; block-size: 100%; object-fit: cover; }
.gallery-media :deep(.media-placeholder) { display: grid; grid-template-rows: minmax(0, 1fr) auto; }
.gallery-media :deep(.media-placeholder__frame) { aspect-ratio: auto; }
.gallery-media :deep(.media-placeholder__caption) { overflow-wrap: anywhere; }
.gallery-media :deep(.media-placeholder__caption > span:last-child) { font-size: 0; }
.gallery-media :deep(.media-placeholder__caption > span:last-child)::after {
  content: var(--gallery-ratio-label);
  font-size: var(--type-label);
}
</style>
