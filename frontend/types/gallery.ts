export interface GalleryImageData {
  id: number;
  title: string;
  caption: string;
  image_key: string;
  image_path: string;
  alt_text: string;
  layout_variant: 'wide' | 'portrait' | 'standard';
}
