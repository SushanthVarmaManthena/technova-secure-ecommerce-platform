import apiClient from "@/lib/api-client";
import { toAbsoluteMediaUrl } from "@/utils/mediaUrl";

export interface OrderItem {
  id: string;
  product: string;
  product_id: string;
  product_title: string;
  product_slug: string;
  product_image: string | null;
  quantity: number;
  price: string;
  color?: string;
  size?: string;
  has_review?: boolean;
  rating?: number;
  product_snapshot: {
    id: string;
    title: string;
    slug: string;
    price: string;
    image: string | null;
  };
}

export interface Order {
  id: string;
  order_number: string;
  user: string;
  user_email: string;
  status: 'pending' | 'paid' | 'processing' | 'shipped' | 'delivered' | 'cancelled' | 'refunded';
  subtotal: string;
  tax: string;
  shipping_cost: string;
  shipping?: string;
  discount: string;
  total: string;
  payment_intent_id?: string | null;
  payment_method?: string | null;
  paid_at?: string | null;
  shipping_address: string;
  tracking_number?: string | null;
  items: OrderItem[];
  created_at: string;
  updated_at: string;
}

export interface Coupon {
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
}

export interface CouponValidation {
  valid: boolean;
  error?: string;
  discount?: number;
  coupon?: {
    code: string;
    name: string;
    discount_type: string;
    discount_value: number;
  };
  message?: string;
}

export interface OrderStats {
  total_orders: number;
  pending_orders: number;
  processing_orders: number;
  shipped_orders: number;
  delivered_orders: number;
  cancelled_orders: number;
  total_revenue: number;
}

export interface PaymentIntentResponse {
  payment_intent_id: string;
  client_secret: string;
  amount: number;
  currency: string;
}

export const orderService = {
  normalizeOrder(order: Order): Order {
    const shippingAddress = order.shipping_address || '';
    
    const shippingCost = order.shipping_cost ?? order.shipping ?? "0";
    const discount = order.discount ?? "0";
    
    return {
      ...order,
      shipping_address: shippingAddress,
      shipping_cost: shippingCost,
      discount: discount,
      items: (order.items || []).map((item) => ({
        ...item,
        product_id: item.product_id || item.product,
        product_slug: item.product_slug || item.product_snapshot?.slug,
        product_image: toAbsoluteMediaUrl(item.product_image),
        product_snapshot: item.product_snapshot
          ? {
              ...item.product_snapshot,
              image: toAbsoluteMediaUrl(item.product_snapshot.image),
            }
          : item.product_snapshot,
      })),
    };
  },

  /**
   * Get all orders for the authenticated user
   */
  getOrders: async (params?: any): Promise<Order[]> => {
    const response = await apiClient.get("/orders/", { params });
    const orders = response.data.results || response.data || [];
    return orders.map((order: Order) => orderService.normalizeOrder(order));
  },

  /**
   * Get a single order by ID
   */
  getOrderById: async (orderId: string): Promise<Order> => {
    const response = await apiClient.get(`/orders/${orderId}/`);
    return orderService.normalizeOrder(response.data);
  },

  /**
   * Create a new order
   */
  createOrder: async (orderData: {
    items: Array<{ product_id: string; quantity: number; price: number }>;
    shipping_address: {
      street: string;
      city: string;
      state: string;
      zip: string;
      country: string;
    };
    payment_method: string;
    coupon_code?: string;
  }): Promise<Order> => {
    const response = await apiClient.post("/orders/create/", orderData);
    return response.data;
  },

  /**
   * Create Stripe PaymentIntent for an order
   */
  createPaymentIntent: async (orderId: string): Promise<PaymentIntentResponse> => {
    const response = await apiClient.post("/orders/payments/create-intent/", {
      order_id: orderId,
    });
    return response.data;
  },

  /**
   * Confirm payment on backend after Stripe.js confirmation
   */
  confirmPayment: async (paymentIntentId: string, paymentMethod = "card"): Promise<Order> => {
    const response = await apiClient.post("/orders/payments/confirm/", {
      payment_intent_id: paymentIntentId,
      payment_method: paymentMethod,
    });
    return response.data;
  },

  /**
   * Cancel an order
   */
  cancelOrder: async (orderId: string): Promise<Order> => {
    const response = await apiClient.post(`/orders/${orderId}/cancel/`);
    return response.data;
  },

  /**
   * Validate a coupon code
   */
  validateCoupon: async (code: string, orderAmount: number): Promise<CouponValidation> => {
    const response = await apiClient.post("/orders/coupons/validate/", {
      code,
      order_amount: orderAmount,
    });
    return response.data;
  },

  // Admin endpoints

  /**
   * Get all orders (admin)
   */
  getAllOrders: async (params?: any): Promise<Order[]> => {
    const response = await apiClient.get("/orders/admin/orders/", { params });
    return response.data.results || response.data;
  },

  /**
   * Get order by ID (admin)
   */
  getOrderByIdAdmin: async (orderId: string): Promise<Order> => {
    const response = await apiClient.get(`/orders/admin/orders/${orderId}/`);
    return response.data;
  },

  /**
   * Update order status (admin)
   */
  updateOrderStatus: async (orderId: string, status: string): Promise<Order> => {
    const response = await apiClient.patch(`/orders/admin/orders/${orderId}/status/`, { status });
    return response.data;
  },

  /**
   * Add tracking number (admin)
   */
  addTrackingNumber: async (orderId: string, trackingNumber: string): Promise<Order> => {
    const response = await apiClient.patch(`/orders/admin/orders/${orderId}/tracking/`, {
      tracking_number: trackingNumber,
    });
    return response.data;
  },

  /**
   * Get order statistics (admin)
   */
  getOrderStats: async (): Promise<OrderStats> => {
    const response = await apiClient.get("/orders/admin/stats/");
    return response.data;
  },

  /**
   * Get all coupons (admin)
   */
  getCoupons: async (): Promise<Coupon[]> => {
    const response = await apiClient.get("/orders/admin/coupons/");
    return response.data.results || response.data;
  },

  /**
   * Create a coupon (admin)
   */
  createCoupon: async (couponData: Partial<Coupon>): Promise<Coupon> => {
    const response = await apiClient.post("/orders/admin/coupons/", couponData);
    return response.data;
  },

  /**
   * Update a coupon (admin)
   */
  updateCoupon: async (couponId: string, couponData: Partial<Coupon>): Promise<Coupon> => {
    const response = await apiClient.put(`/orders/admin/coupons/${couponId}/`, couponData);
    return response.data;
  },

  /**
   * Delete a coupon (admin)
   */
  deleteCoupon: async (couponId: string): Promise<void> => {
    await apiClient.delete(`/orders/admin/coupons/${couponId}/`);
  },

  /**
   * Toggle coupon status (admin)
   */
  toggleCouponStatus: async (couponId: string): Promise<Coupon> => {
    const response = await apiClient.post(`/orders/admin/coupons/${couponId}/toggle/`);
    return response.data;
  },
};
