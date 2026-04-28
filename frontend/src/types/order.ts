export type OrderItem = {
  id: string;
  product: string;
  product_title: string;
  product_image: string | null;
  quantity: number;
  price: string;
  product_snapshot: {
    id: string;
    title: string;
    slug: string;
    price: string;
    image: string | null;
  };
};

export type Order = {
  id: string;
  order_number: string;
  user: string;
  user_email: string;
  status: 'pending' | 'paid' | 'processing' | 'shipped' | 'delivered' | 'cancelled' | 'refunded';
  subtotal: string;
  tax: string;
  shipping: string;
  total: string;
  payment_intent_id: string | null;
  payment_method: string | null;
  paid_at: string | null;
  shipping_address: {
    street: string;
    city: string;
    state: string;
    zip: string;
    country: string;
  };
  tracking_number: string | null;
  items: OrderItem[];
  created_at: string;
  updated_at: string;
};
