"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { adminOrderService } from "@/services/adminOrderService";
import { formatPrice } from "@/utils/formatPrice";

export default function AdminOrderDetailsPage() {
  const { loading: authLoading, isAdmin } = useAuth();
  const params = useParams();
  const router = useRouter();
  const id = params?.id as string;

  const [order, setOrder] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!authLoading && !isAdmin) {
      router.push("/signin");
    }
  }, [authLoading, isAdmin, router]);

  useEffect(() => {
    if (isAdmin) {
      fetchOrder();
    }
  }, [isAdmin, id]);

  const fetchOrder = async () => {
    try {
      const data = await adminOrderService.getOrder(id);
      setOrder(data);
    } catch (err) {
      console.error("Error fetching order:", err);
      setError("Failed to load order details.");
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (newStatus: string) => {
    setUpdating(true);
    try {
      await adminOrderService.updateOrderStatus(id, newStatus);
      await fetchOrder(); // Refresh data
    } catch (err) {
      console.error("Error updating status:", err);
      alert("Failed to update order status.");
    } finally {
      setUpdating(false);
    }
  };

  if (authLoading || loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
        </div>
      </div>
    );
  }

  if (!order) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <p className="text-red-500">{error || "Order not found."}</p>
        <Link href="/admin/orders" className="text-blue mt-4 inline-block underline">Back to Orders</Link>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-dark mb-2">Order #{order.order_number || id.slice(0, 8).toUpperCase()}</h1>
          <p className="text-dark-4">Placed on {new Date(order.created_at).toLocaleString()}</p>
        </div>
        <div className="flex gap-4">
          <Link
            href="/admin/orders"
            className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
          >
            ← Back to Orders
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          {/* Order Items */}
          <div className="bg-white rounded-xl border border-gray-3 overflow-hidden shadow-sm">
            <div className="px-6 py-4 border-b border-gray-3 bg-gray-50">
              <h3 className="font-semibold text-dark">Order Items</h3>
            </div>
            <div className="divide-y divide-gray-3">
              {order.items?.map((item: any) => (
                <div key={item.id} className="p-6 flex items-center">
                  <div className="h-16 w-16 bg-gray-100 rounded flex-shrink-0 overflow-hidden">
                    {item.product?.images?.[0]?.image && (
                      <img src={item.product.images[0].image} alt={item.product_name} className="h-full w-full object-cover" />
                    )}
                  </div>
                  <div className="ml-4 flex-grow">
                    <h4 className="text-dark font-medium">{item.product_name}</h4>
                    <p className="text-sm text-dark-4">SKU: {item.sku || "N/A"}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-dark font-semibold">{formatPrice(parseFloat(item.price))}</p>
                    <p className="text-sm text-dark-4">Qty: {item.quantity}</p>
                  </div>
                </div>
              ))}
            </div>
            <div className="bg-gray-50 px-6 py-4 flex justify-end">
               <div className="w-1/2 space-y-2">
                  <div className="flex justify-between text-dark-4">
                    <span>Subtotal</span>
                    <span>{formatPrice(parseFloat(order.total) - parseFloat(order.shipping_cost || 0))}</span>
                  </div>
                  <div className="flex justify-between text-dark-4">
                    <span>Shipping</span>
                    <span>{formatPrice(parseFloat(order.shipping_cost || 0))}</span>
                  </div>
                  <div className="flex justify-between text-xl font-bold text-dark pt-2 border-t border-gray-3">
                    <span>Total</span>
                    <span>{formatPrice(parseFloat(order.total))}</span>
                  </div>
               </div>
            </div>
          </div>

          {/* Customer Info */}
          <div className="bg-white rounded-xl border border-gray-3 shadow-sm p-6">
             <h3 className="font-semibold text-dark mb-4 border-b border-gray-3 pb-2">Shipping Information</h3>
             <div className="grid grid-cols-2 gap-4">
                <div>
                   <p className="text-sm text-dark-4 mb-1">Customer Name</p>
                   <p className="font-medium text-dark">{order.user?.first_name} {order.user?.last_name || order.user?.email}</p>
                </div>
                <div>
                   <p className="text-sm text-dark-4 mb-1">Status</p>
                   <span className={`px-2 py-1 text-xs font-semibold rounded-full bg-blue/10 text-blue`}>{order.status}</span>
                </div>
                <div className="col-span-2">
                   <p className="text-sm text-dark-4 mb-1">Address</p>
                   <p className="text-dark">{order.shipping_address || "No address provided"}</p>
                </div>
             </div>
          </div>
        </div>

        <div className="space-y-8">
           {/* Actions Panel */}
           <div className="bg-white rounded-xl border border-gray-3 shadow-sm p-6">
              <h3 className="font-semibold text-dark mb-4">Order Status</h3>
              <div className="space-y-4">
                 <p className="text-sm text-dark-4">Current Status: <span className="font-semibold text-dark capitalize">{order.status}</span></p>
                 <div className="grid grid-cols-1 gap-2">
                    <button 
                      onClick={() => handleStatusChange("Processing")}
                      disabled={updating || order.status === "Processing"}
                      className="w-full py-2 px-4 bg-gray-100 text-dark rounded-lg hover:bg-gray-200 transition-colors disabled:opacity-50"
                    >
                      Mark as Processing
                    </button>
                    <button 
                      onClick={() => handleStatusChange("Shipped")}
                      disabled={updating || order.status === "shipped"}
                      className="w-full py-2 px-4 bg-blue/10 text-blue rounded-lg hover:bg-blue/20 transition-colors disabled:opacity-50"
                    >
                      Mark as Shipped
                    </button>
                    <button 
                      onClick={() => handleStatusChange("Delivered")}
                      disabled={updating || order.status === "delivered"}
                      className="w-full py-2 px-4 bg-green-100 text-green-800 rounded-lg hover:bg-green-200 transition-colors disabled:opacity-50"
                    >
                      Mark as Delivered
                    </button>
                    <button 
                      onClick={() => handleStatusChange("Cancelled")}
                      disabled={updating || order.status === "cancelled"}
                      className="w-full py-2 px-4 bg-red-100 text-red-800 rounded-lg hover:bg-red-200 transition-colors disabled:opacity-50"
                    >
                      Cancel Order
                    </button>
                 </div>
              </div>
           </div>
        </div>
      </div>
    </div>
  );
}
