export interface SiteSettingsData {
  name: string;
  slogan: string;
  description: string;
  phone: string;
  email: string;
  address: string;
  telegram_url: string;
  whatsapp_url: string;
  logo_url: string;
  favicon_url: string;
}

export interface PageContentItem {
  title: string;
  text: string;
}

export interface PageContentBlock {
  eyebrow: string;
  title: string;
  title_continuation: string;
  subtitle: string;
  body: string;
  cta_label: string;
  cta_url: string;
  secondary_cta_label: string;
  secondary_cta_url: string;
  items: PageContentItem[];
}

type PageContentKey = 'hero' | 'wheel' | 'about' | 'scenarios' | 'services' | 'territory'
  | 'gallery_heading' | 'faq_heading' | 'booking' | 'catalog' | 'cabin_detail' | 'footer' | 'not_found';

export type PageContent = Partial<Record<PageContentKey, PageContentBlock>>;

export interface PageMeta {
  title: string;
  description: string;
}
