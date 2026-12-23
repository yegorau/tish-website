export type TerritoryPointType = 'cabin' | 'sauna' | 'campfire' | 'parking' | 'pier' | 'other';

export interface TerritoryCabinData {
  slug: string;
  name: string;
  url: string;
}

export interface TerritoryServiceData {
  slug: string;
  name: string;
  price: string | null;
  price_type: 'fixed' | 'per_person' | 'per_hour' | 'free';
}

export interface TerritoryPointData {
  id: number;
  slug: string;
  name: string;
  point_type: TerritoryPointType;
  short_description: string;
  x_percent: number;
  y_percent: number;
  asset_key: string;
  image_path?: string;
  image_alt?: string;
  cabin: TerritoryCabinData | null;
  service: TerritoryServiceData | null;
}
