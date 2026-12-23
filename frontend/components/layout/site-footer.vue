<script setup lang="ts">
import { computed } from 'vue';
import { cmsHref, cmsText, externalLinkAttrs, useCms } from '../../composables/use-cms';
import UiContainer from '../ui/ui-container.vue';
import UiDivider from '../ui/ui-divider.vue';
import UiLink from '../ui/ui-link.vue';
import UiText from '../ui/ui-text.vue';

const { site, content, brand } = useCms();
const block = computed(() => content.value?.footer);
const description = computed(() => cmsText(block.value?.subtitle)
  || cmsText(site.value?.slogan) || cmsText(site.value?.description, 'Архитектурные дома у леса и озера'));
const address = computed(() => cmsText(site.value?.address));
const note = computed(() => cmsText(block.value?.body, address.value ? '' : 'Ленинградская область'));
const backHref = computed(() => cmsHref(block.value?.cta_url) || '#top');
const contacts = computed(() => {
  const phone = cmsText(site.value?.phone);
  const tel = phone.replace(/[\s().-]/g, '');
  const email = cmsText(site.value?.email);
  return [
    { label: phone, href: /^\+?\d{7,15}$/.test(tel) ? `tel:${tel}` : '' },
    { label: email, href: /^[^\s@]+@[^\s@]+\.[^\s@]+$/u.test(email) ? `mailto:${encodeURIComponent(email).replace('%40', '@')}` : '' },
    { label: 'Telegram', href: cmsHref(site.value?.telegram_url, false) },
    { label: 'WhatsApp', href: cmsHref(site.value?.whatsapp_url, false) },
  ].filter(({ href }) => href);
});
</script>

<template>
  <footer class="site-footer" data-tone="dark">
    <UiContainer>
      <div class="site-footer__main">
        <div>
          <UiText as="span" variant="display" class="site-footer__brand">{{ brand }}</UiText>
          <UiText tone="secondary">{{ description }}</UiText>
          <ul v-if="contacts.length" class="site-footer__contacts" aria-label="Контакты">
            <li v-for="contact in contacts" :key="contact.label">
              <UiLink :href="contact.href" v-bind="externalLinkAttrs(contact.href)">{{ contact.label }}</UiLink>
            </li>
          </ul>
        </div>
        <UiLink :href="backHref" class="site-footer__back" v-bind="externalLinkAttrs(backHref)">{{ cmsText(block?.cta_label, 'К началу') }} <span aria-hidden="true">↑</span></UiLink>
      </div>
      <UiDivider decorative />
      <div class="site-footer__notes">
        <div v-if="address || note">
          <UiText v-if="address" variant="label" tone="secondary">{{ address }}</UiText>
          <UiText v-if="note && note !== address && (!address || note !== 'Ленинградская область')" variant="label" tone="secondary">{{ note }}</UiText>
        </div>
        <UiText variant="label" tone="secondary">{{ cmsText(block?.eyebrow, 'Демонстрационный проект') }}</UiText>
      </div>
    </UiContainer>
  </footer>
</template>

<style scoped>
.site-footer { padding-block-start: var(--section-space); overflow-wrap: anywhere; }

.site-footer__contacts {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-6);
  margin-block-start: var(--space-4);
}

.site-footer__main {
  display: flex;
  justify-content: space-between;
  align-items: end;
  flex-wrap: wrap;
  gap: var(--space-6) var(--space-12);
  padding-block-end: var(--space-12);
}

.site-footer__brand { display: block; margin-block-end: var(--space-4); }

.site-footer__back {
  display: inline-flex;
  align-items: center;
  gap: var(--space-3);
  min-block-size: 2.75rem;
}

.site-footer__notes {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-8);
  padding-block: var(--space-6);
}
</style>
