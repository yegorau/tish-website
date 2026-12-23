import { usePage } from '@inertiajs/vue3';
import { computed } from 'vue';
import type { PageContent, PageContentBlock, PageMeta, SiteSettingsData } from '../types/cms';

interface CmsPageProps {
  [key: string]: unknown;
  site_settings: SiteSettingsData;
  page_content: PageContent;
  page_meta: PageMeta;
}

export function useCms() {
  const page = usePage<CmsPageProps>();
  const site = computed(() => page.props.site_settings);
  const content = computed(() => page.props.page_content);
  const meta = computed(() => page.props.page_meta);
  const brand = computed(() => cmsText(site.value?.name, 'ТИШЬ'));
  return { site, content, meta, brand };
}

export function cmsText(value?: string, fallback = ''): string {
  return value?.trim() || fallback;
}

export function cmsHeading(block: PageContentBlock | undefined, fallback: string): string {
  return [cmsText(block?.title, fallback), cmsText(block?.title_continuation)].filter(Boolean).join(' ');
}

export function cmsHref(value?: string, allowLocal = true): string {
  const href = cmsText(value);
  if (!href || /[\s\\\x00-\x1f\x7f]/u.test(href)) return '';
  if (allowLocal && (href.startsWith('#') || (href.startsWith('/') && !href.startsWith('//')))) return href;
  if (!/^https?:\/\//i.test(href)) return '';
  try {
    const url = new URL(href);
    return url.hostname && !url.username && !url.password ? href : '';
  } catch {
    return '';
  }
}

export function externalLinkAttrs(href: string) {
  return /^https?:\/\//i.test(href) ? { target: '_blank', rel: 'noopener noreferrer' } : {};
}
