<script setup lang="ts">
import { Head } from '@inertiajs/vue3';
import { cmsHref, useCms } from '../../composables/use-cms';

const { site, meta } = useCms();
</script>

<template>
  <Head :title="meta.title">
    <meta v-if="meta.description" head-key="description" name="description" :content="meta.description" />
    <link head-key="favicon" rel="icon" :href="cmsHref(site.favicon_url) || 'data:,'" />
  </Head>
</template>
