export type Coupon = {
  id: string;
  code: string;
  name: string;
  discount_type: 'percentage' | 'fixed';
  discount_value: number;
  max_redemptions: number;
  times_redeemed: number;
  min_order_amount: number;
  expires_at: string | null;
  is_active: boolean;
  created_at: string;
};
