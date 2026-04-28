"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { formatPrice } from "@/utils/formatPrice";
import { orderService, Order, OrderItem } from "@/services/orderService";
import Image from "next/image";

export default function OrdersPage() {
  const { user, loading: authLoading, isCustomer } = useAuth();
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading && !isCustomer) {
      window.location.href = "/signin";
    }
  }, [authLoading, isCustomer]);

  useEffect(() => {
    if (isCustomer) {
      fetchOrders();
    }
  }, [isCustomer]);

  const fetchOrders = async () => {
    try {
      const data = await orderService.getOrders();
      setOrders(data);
    } catch (error) {
      console.error("Error fetching orders:", error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case "pending":
        return "bg-yellow-100 text-yellow-800";
      case "paid":
        return "bg-green-100 text-green-800";
      case "processing":
        return "bg-blue-100 text-blue-800";
      case "shipped":
        return "bg-purple-100 text-purple-800";
      case "delivered":
        return "bg-green-100 text-green-800";
      case "cancelled":
        return "bg-red-100 text-red-800";
      case "refunded":
        return "bg-gray-100 text-gray-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  if (authLoading || loading) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="flex items-center justify-center min-h-[400px]">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="pb-20">
      <div className="container">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-dark mb-2">My Orders</h1>
            <p className="text-dark-4">Track and manage your orders</p>
          </div>
          <Link
            href="/dashboard"
            className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
          >
            ← Back to Dashboard
          </Link>
        </div>

        {orders.length > 0 ? (
          <div className="space-y-6">
            {orders.map((order) => (
              <div key={order.id} className="bg-white rounded-xl border border-gray-3 overflow-hidden">
                {/* Order Header */}
                <div className="bg-gray-50 p-4 border-b border-gray-3 flex items-center justify-between">
                  <div>
                    <Link href={`/dashboard/orders/${order.id}`} className="font-semibold text-dark hover:text-blue">
                      Order #{order.order_number}
                    </Link>
                    <p className="text-sm text-dark-4">
                      {new Date(order.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(order.status)}`}>
                    {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                  </span>
                </div>

                {/* Order Items */}
                <div className="p-4">
                  <div className="space-y-3 mb-4">
                    {order.items.map((item: OrderItem) => (
                      <div key={item.id} className="flex items-center gap-4">
                        <div className="w-16 h-16 relative bg-[#F6F7FB] rounded-lg overflow-hidden">
                          <Image
                            src={item.product_image || "/images/products/placeholder.jpg"}
                            alt={item.product_title}
                            fill
                            className="object-cover"
                          />
                        </div>
                        <div className="flex-1">
                          <p className="text-dark font-medium">{item.product_title}</p>
                          <p className="text-dark-4 text-sm">
                            {item.quantity} × {formatPrice(parseFloat(item.price))}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="border-t border-gray-3 pt-4 flex justify-between items-center">
                    <span className="font-semibold text-dark">Total</span>
                    <span className="text-xl font-bold text-blue">{formatPrice(parseFloat(order.total))}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-16 bg-white rounded-xl border border-gray-3">
            <span className="text-6xl block mb-4">📦</span>
            <h3 className="text-xl font-semibold text-dark mb-2">No orders yet</h3>
            <p className="text-dark-4 mb-6">You haven't placed any orders yet.</p>
            <Link
              href="/products"
              className="inline-block px-6 py-3 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors"
            >
              Start Shopping
            </Link>
          </div>
        )}
      </div>
    </section>
  );
}
