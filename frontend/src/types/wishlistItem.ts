import { Product } from "./product";

export type WishlistItem = {
  id: string;
  user: string;
  product: Product;
  product_id: string;
  product_title: string;
  product_slug: string;
  product_image: string | null;
  price: string | number;
  quantity: number;
  color: string | null;
  created_at: string;
  updated_at: string;
};
