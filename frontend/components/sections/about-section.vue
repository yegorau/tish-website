<script setup lang="ts">

import CabinPhoto from '../cabins/cabin-photo.vue';
import UiContainer from '../ui/ui-container.vue';
import UiMediaPlaceholder from '../ui/ui-media-placeholder.vue';
import UiText from '../ui/ui-text.vue';

const assetBase = import.meta.env.BASE_URL;

interface AboutContent {
  eyebrow: string;
  title: string;
  titleContinuation: string;
  introduction: string;
  description: string;
  highlights: string[];
}

withDefaults(defineProps<{ content?: AboutContent }>(), {
  content: () => ({
    eyebrow: '03 / О ПРОСТРАНСТВЕ',
    title: 'Ближе к природе.',
    titleContinuation: 'Дальше от лишнего.',
    introduction: 'ТИШЬ — пространство архитектурных домов среди хвойного леса. Здесь нет случайных деталей: только продуманная архитектура, собственный ритм и природа, которая становится частью каждого дня.',
    description: 'Отдельные дома, панорамные окна, приватные террасы и маршруты к воде. Всё, чтобы переключиться с городского темпа на свой.',
    highlights: ['Архитектурные дома', 'Приватная территория', 'Лес и озеро'],
  }),
});

</script>

<template>
  <section id="about" class="about" data-tone="dark" aria-labelledby="about-title">
    <UiContainer>
      <UiText class="about__eyebrow" variant="label" tone="secondary">{{ content.eyebrow }}</UiText>
      <h2 id="about-title" v-reveal class="about__title">
        {{ content.title }}
        <span>{{ content.titleContinuation }}</span>
      </h2>

      <div class="about__layout">
        <div class="about__copy">
          <div v-reveal class="about__paragraphs">
            <p class="about__introduction">{{ content.introduction }}</p>
            <UiText class="about__description" tone="secondary">{{ content.description }}</UiText>
          </div>
          <ul v-reveal="80" class="about__highlights" role="list">
            <li v-for="highlight in content.highlights" :key="highlight">{{ highlight }}</li>
          </ul>
        </div>

        <div id="about-architecture-main" v-reveal="80" class="about__media">
          <CabinPhoto
            :file-path="`${assetBase}images/about/about-architecture-main.png`"
            alt="Архитектурный дом на опушке соснового леса"
          >
            <UiMediaPlaceholder label="about-architecture-main" aria-hidden="true" />
          </CabinPhoto>
        </div>
      </div>
    </UiContainer>
  </section>
</template>

<style scoped>
@reference '../../style.css';

.about {
  padding-block: var(--section-space);
}

.about__eyebrow {
  padding-block-end: var(--space-4);
  border-block-end: 1px solid var(--ui-line);
}

.about__title {
  margin-block: var(--space-8) var(--space-12);
  font-size: clamp(1.875rem, 10vw, 2.75rem);
  font-weight: 500;
  line-height: 1.03;
  letter-spacing: -0.06em;
  text-wrap: balance;
  overflow-wrap: anywhere;
}

.about__title span {
  display: block;
  color: color-mix(in srgb, var(--color-border) 70%, var(--color-dark));
}

.about__layout,
.about__copy,
.about__paragraphs {
  display: grid;
  gap: var(--space-8);
}

.about__paragraphs {
  gap: var(--space-4);
}

.about__introduction {
  max-inline-size: 36ch;
  font-size: clamp(1.125rem, 1rem + 0.5vw, 1.375rem);
  line-height: 1.5;
  text-wrap: pretty;
}

.about__description {
  max-inline-size: 42ch;
}

.about__highlights {
  border-block-start: 1px solid var(--ui-line);
  font-size: var(--type-label);
  font-weight: 500;
  letter-spacing: 0.02em;
}

.about__highlights li {
  padding-block: var(--space-3);
  border-block-end: 1px solid var(--ui-line);
}

.about__media {
  --media-placeholder-background: color-mix(in srgb, var(--color-forest) 40%, var(--color-dark));
  --media-placeholder-ink: var(--ui-secondary);
  --media-placeholder-line: var(--ui-line);
  position: relative;
  display: grid;
  grid-template-rows: minmax(0, 1fr);
  aspect-ratio: 16 / 9;
  min-inline-size: 0;
  overflow: hidden;
  border: 1px solid var(--ui-line);
  background: var(--media-placeholder-background);
}

.about__media :deep(.media-placeholder) {
  display: grid;
  grid-template-rows: minmax(0, 1fr) auto;
}

.about__media :deep(.media-placeholder__frame) { aspect-ratio: auto; }

@media (width >= theme(--breakpoint-tablet)) {
  .about__title {
    margin-block: var(--space-12);
    font-size: var(--type-display);
  }

  .about__layout {
    gap: var(--space-12);
  }

  .about__copy {
    grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
    align-items: end;
  }
}

@media (width >= theme(--breakpoint-desktop)) {
  .about__title {
    margin-block-end: var(--space-16);
  }

  .about__layout {
    grid-template-columns: repeat(12, minmax(0, 1fr));
    column-gap: var(--space-6);
    align-items: start;
  }

  .about__copy {
    grid-column: 1 / span 4;
    grid-template-columns: minmax(0, 1fr);
  }

  .about__media {
    grid-column: 6 / -1;
  }
}


</style>
