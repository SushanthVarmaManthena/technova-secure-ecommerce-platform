import { Product } from "./product";

export type Countdown = {
  id: string;
  expire_date: string;
  title: string;
  subtitle?: string | null;
  product: Product;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};
