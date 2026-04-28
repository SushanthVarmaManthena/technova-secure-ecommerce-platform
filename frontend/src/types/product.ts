export type ProductVariant = {
  id: string;
  sku: string | null;
  color: string | null;
  size: string | null;
  image: string;
  price_override: string | null;
  quantity: number;
  is_default: boolean;
};

export type Review = {
  id: string;
  user: {
    id: string;
    email: string;
    first_name: string;
    last_name: string;
    image: string | null;
  };
  ratings: number;
  comment: string;
  is_approved: boolean;
  created_at: string;
};

export type Product = {
  id: string;
  title: string;
  slug: string;
  description: string | null;
  short_description: string | null;
  price: string | number;
  discounted_price: string | number | null;
  /** stock_quantity from backend — aliased as quantity for convenience */
  stock_quantity: number;
  sku: string | null;
  tags?: string[];
  category: {
    id: string;
    name: string;
    slug: string;
  };
  is_featured: boolean;
  is_new_arrival: boolean;
  is_best_seller: boolean;
  is_active: boolean;
  meta_title: string | null;
  meta_description: string | null;
  /** variants from backend (source: product_variants) */
  variants?: ProductVariant[];
  reviews?: Review[];
  avg_rating: number;
  total_reviews: number;
  created_at: string;
  updated_at: string;
};
