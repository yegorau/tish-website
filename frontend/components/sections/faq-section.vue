<script setup lang="ts">
import { ref } from 'vue';
import UiContainer from '../ui/ui-container.vue';
import UiText from '../ui/ui-text.vue';
import type { FAQItemData } from '../../types/faq';
import { cmsHeading, cmsText } from '../../composables/use-cms';
import type { PageContentBlock } from '../../types/cms';

defineProps<{ items: FAQItemData[]; content?: PageContentBlock }>();

const openId = ref<number | null>(null);
</script>

<template>
  <section v-if="items.length" id="faq" class="faq" aria-labelledby="faq-title">
    <UiContainer class="faq__layout">
      <header v-reveal>
        <UiText variant="label" tone="secondary" class="faq__label">{{ cmsText(content?.eyebrow, '08 / ВОПРОСЫ И ОТВЕТЫ') }}</UiText>
        <UiText id="faq-title" as="h2" variant="title" class="faq__title">{{ cmsHeading(content, 'Прежде чем оказаться в тишине.') }}</UiText>
        <UiText v-if="cmsText(content?.subtitle) || cmsText(content?.body)" tone="secondary">{{ cmsText(content?.subtitle) || cmsText(content?.body) }}</UiText>
      </header>

      <ul v-reveal class="faq__items" role="list">
        <li v-for="item in items" :key="item.id" class="faq__item">
          <h3>
            <button
              class="faq__question"
              type="button"
              :aria-expanded="openId === item.id"
              :aria-controls="`faq-answer-${item.id}`"
              @click="openId = openId === item.id ? null : item.id"
            >
              <span>{{ item.question }}</span>
              <span class="faq__icon" aria-hidden="true"></span>
            </button>
          </h3>
          <div
            :id="`faq-answer-${item.id}`"
            class="faq__answer"
            :class="{ 'faq__answer--open': openId === item.id }"
            :inert="openId !== item.id"
            :aria-hidden="openId !== item.id"
          >
            <div class="faq__clip">
              <p>{{ item.answer }}</p>
            </div>
          </div>
        </li>
      </ul>
    </UiContainer>
  </section>
</template>

<style scoped>
.faq {
  padding-block: var(--section-space);
  background: var(--color-paper);
}

.faq__layout {
  display: grid;
  align-items: start;
  gap: var(--space-8) var(--space-12);
}

.faq__label { margin-block-end: var(--space-4); }
.faq__title { max-inline-size: 15ch; }
.faq__items { min-inline-size: 0; border-block-start: 1px solid var(--ui-line); }
.faq__item { border-block-end: 1px solid var(--ui-line); }

.faq__question {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: var(--space-4);
  inline-size: 100%;
  min-block-size: 3.5rem;
  padding-block: var(--space-4);
  font-size: clamp(1rem, .875rem + .5vw, 1.25rem);
  font-weight: 500;
  line-height: 1.4;
  text-align: start;
  overflow-wrap: anywhere;
  cursor: pointer;
}

.faq__icon {
  position: relative;
  inline-size: 1rem;
  block-size: 1rem;
  color: var(--ui-secondary);
}

.faq__icon::before,
.faq__icon::after {
  position: absolute;
  inset: 50% 0 auto;
  border-block-start: 1px solid;
  content: '';
}

.faq__icon::after { transform: rotate(90deg); }
.faq__question[aria-expanded='true'] .faq__icon::after { opacity: 0; }

.faq__answer {
  display: grid;
  grid-template-rows: 0fr;
  transition: grid-template-rows 220ms cubic-bezier(.23, 1, .32, 1);
}

.faq__answer--open { grid-template-rows: 1fr; }
.faq__clip { min-block-size: 0; overflow: hidden; }
.faq__clip p {
  max-inline-size: 65ch;
  padding-block-end: var(--space-4);
  padding-inline-end: var(--space-8);
  color: var(--ui-secondary);
  white-space: pre-line;
  overflow-wrap: anywhere;
}

@media (min-width: 44rem) {
  .faq__layout { grid-template-columns: minmax(0, 4fr) minmax(0, 7fr); }
}

@media (prefers-reduced-motion: reduce) {
  .faq__answer { transition: none; }
}
</style>
