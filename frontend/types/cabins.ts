export interface CabinTypeData {
  slug: string;
  name: string;
}

export interface AmenityData {
  slug: string;
  name: string;
  icon: string;
}

export interface ImageData {
  asset_key: string;
  file_path: string;
  alt: string;
  category: string;
  is_cover: boolean;
}

export interface ServiceData {
  slug: string;
  name: string;
  description: string;
  price: string | null;
  price_type: string;
  image_key: string;
  image_path: string;
  image_alt?: string;
}

export interface ScenarioData {
  slug: string;
  name: string;
  short_description: string;
  description: string;
  image_key: string;
  image_path: string;
}

export interface CabinCardData {
  slug: string;
  name: string;
  short_description: string;
  max_guests: number;
  area_sqm: number | null;
  price_from: string | null;
  price_is_demo: boolean;
  url: string;
  cabin_type: CabinTypeData;
  cover: ImageData | null;
  amenities: AmenityData[];
}

export interface ScenarioListData extends ScenarioData {
  id: number;
  image_alt?: string;
  cabins: CabinCardData[];
  services: ServiceData[];
}

export interface CabinDetailData extends CabinCardData {
  description: string;
  images: ImageData[];
  services: ServiceData[];
  scenarios: ScenarioData[];
  meta_title: string;
  meta_description: string;
}
