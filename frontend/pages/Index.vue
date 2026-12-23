<script setup lang="ts">
import { Head } from '@inertiajs/vue3';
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

const props = defineProps<{
  cabins?: CabinCardData[];
  scenarios?: ScenarioListData[];
  services?: ServiceData[];
  territory_points: TerritoryPointData[];
  gallery_images: GalleryImageData[];
  faq_items: FAQItemData[];
  booking_action: string;
  booking_cabin: string;
  csrf_token: string;
}>();
</script>

<template>
  <Head title="ТИШЬ — Архитектура тишины">
    <meta head-key="description" name="description" content="Архитектурные дома у леса и озера. Исчезнуть из шума. Остаться в тишине." />
  </Head>

  <SiteHeader over-hero :links="[{ href: '/cabins/', label: 'Домики' }, { href: '#territory', label: 'Территория' }]" />
  <main id="content">
    <HomeHero />

    <div id="cabins">
      <CabinWheel :cabins="cabins ?? []" />
    </div>
    <AboutSection />
    <ScenariosSection :scenarios="props.scenarios ?? []" />
    <ServicesSection :services="props.services ?? []" />
    <TerritorySection :points="props.territory_points" />
    <GallerySection :images="props.gallery_images" />
    <FaqSection :items="props.faq_items" />
    <BookingSection :cabins="props.cabins ?? []" :action="props.booking_action" :initial-cabin="props.booking_cabin" :csrf-token="props.csrf_token" />
  </main>
  <SiteFooter />
</template>
