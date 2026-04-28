import { Product } from "./product";

export type HeroSlider = {
  id: string;
  image: string;
  title: string;
  subtitle: string | null;
  link: string | null;
  product?: Product | null;
  order: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type HeroBanner = {
  id: string;
  image: string;
  title: string;
  subtitle: string | null;
  link: string | null;
  product?: Product | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}