<script setup lang="ts">
import { computed } from 'vue';
import { cmsText, useCms } from '../composables/use-cms';
import SiteHead from '../components/layout/site-head.vue';
import SiteFooter from '../components/layout/site-footer.vue';
import SiteHeader from '../components/layout/site-header.vue';

import HomeHero from '../components/sections/home-hero.vue';
import CabinWheel from '../components/cabins/cabin-wheel.vue';
import AboutSection from '../components/sections/about-section.vue';
import ScenariosSection from '../components/sections/scenarios-section.vue';
import ServicesSection from '../components/sections/services-section.vue';
import TerritorySection from '../components/sections/territory-section.vue';
import GallerySection from '../components/sections/gallery-section.vue';
import FaqSection from '../components/sections/faq-section.vue';
import BookingSection from '../components/sections/booking-section.vue';
import type { CabinCardData, ScenarioListData, ServiceData } from '../types/cabins';
import type { TerritoryPointData } from '../types/territory';
import type { GalleryImageData } from '../types/gallery';
import type { FAQItemData } from '../types/faq';
import type { PageContent } from '../types/cms';

const props = defineProps<{
  cabins?: CabinCardData[];
  scenarios?: ScenarioListData[];
  services?: ServiceData[];
  territory_points: TerritoryPointData[];
  gallery_images: GalleryImageData[];
  faq_items: FAQItemData[];
  page_content: PageContent;
  visible_sections: {
    about: boolean;
    scenarios: boolean;
    services: boolean;
    territory: boolean;
    gallery: boolean;
    faq: boolean;
  };
  booking_action: string;
  booking_cabin: string;
  csrf_token: string;
}>();

const { brand } = useCms();
const aboutContent = computed(() => {
  const block = props.page_content?.about;
  const introduction = ' — пространство архитектурных домов среди хвойного леса. Здесь нет случайных деталей: только продуманная архитектура, собственный ритм и природа, которая становится частью каждого дня.';
  const body = cmsText(block?.body);
  return {
    eyebrow: cmsText(block?.eyebrow, '03 / О ПРОСТРАНСТВЕ'),
    title: cmsText(block?.title, 'Ближе к природе.'),
    titleContinuation: cmsText(block?.title_continuation, 'Дальше от лишнего.'),
    introduction: !body || body === `ТИШЬ${introduction}` ? `${brand.value}${introduction}` : body,
    description: cmsText(block?.subtitle, 'Отдельные дома, панорамные окна, приватные террасы и маршруты к воде. Всё, чтобы переключиться с городского темпа на свой.'),
    highlights: block?.items.length
      ? block.items.map(({ title, text }) => [title, cmsText(text)].filter(Boolean).join(' — '))
      : ['Архитектурные дома', 'Приватная территория', 'Лес и озеро'],
  };
});

const headerLinks = computed(() => {
  const links = [{ href: '/cabins/', label: 'Домики' }];
  if (props.visible_sections.territory) links.push({ href: '#territory', label: 'Территория' });
  return links;
});
</script>

<template>
  <SiteHead />

  <SiteHeader over-hero :links="headerLinks" />
  <main id="content">
    <HomeHero :show-territory-link="props.visible_sections.territory" :content="page_content.hero" />

    <div id="cabins">
      <CabinWheel :cabins="cabins ?? []" :content="page_content.wheel" />
    </div>
    <AboutSection v-if="props.visible_sections.about" :content="aboutContent" />
    <ScenariosSection v-if="props.visible_sections.scenarios" :scenarios="props.scenarios ?? []" :content="page_content.scenarios" />
    <ServicesSection v-if="props.visible_sections.services" :services="props.services ?? []" :content="page_content.services" />
    <TerritorySection v-if="props.visible_sections.territory" :points="props.territory_points" :content="page_content.territory" />
    <GallerySection v-if="props.visible_sections.gallery" :images="props.gallery_images" :content="page_content.gallery_heading" />
    <FaqSection v-if="props.visible_sections.faq" :items="props.faq_items" :content="page_content.faq_heading" />
    <BookingSection :cabins="props.cabins ?? []" :action="props.booking_action" :initial-cabin="props.booking_cabin" :csrf-token="props.csrf_token" :content="page_content.booking" />
  </main>
  <SiteFooter />
</template>
