"use client";

import { useState, useEffect, use } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { orderService, Order, OrderItem } from "@/services/orderService";
import { reviewService, ReviewData } from "@/services/reviewService";
import { formatPrice } from "@/utils/formatPrice";
import Image from "next/image";
import toast from "react-hot-toast";

interface ReviewFormData {
  ratings: number;
  comment: string;
}

export default function OrderDetailsPage({ params }: { params: Promise<{ id: string }> }) {
  const { user, loading: authLoading, isCustomer } = useAuth();
  const resolvedParams = use(params);
  const [order, setOrder] = useState<Order | null>(null);
  const [loading, setLoading] = useState(true);
  const [submittingReview, setSubmittingReview] = useState<string | null>(null);
  const [reviewForm, setReviewForm] = useState<ReviewFormData>({ ratings: 5, comment: "" });

  useEffect(() => {
    if (!authLoading && !isCustomer) {
      window.location.href = "/signin";
    }
  }, [authLoading, isCustomer]);

  useEffect(() => {
    if (isCustomer && resolvedParams.id) {
      fetchOrder(resolvedParams.id);
    }
  }, [isCustomer, resolvedParams.id]);

  const fetchOrder = async (id: string) => {
    try {
      const data = await orderService.getOrderById(id);
      console.log("Fetched order data:", data);
      setOrder(data);
    } catch (error) {
      console.error("Error fetching order:", error);
    } finally {
      setLoading(false);
    }
  };

  const submitReview = async (productId: string) => {
    if (!reviewForm.comment.trim()) {
      toast.error("Please write a review comment");
      return;
    }
    
    const existingReview = order?.items.find(i => i.product_id === productId)?.has_review;
    if (existingReview) {
      toast.error("You have already reviewed this product");
      return;
    }
    
    setSubmittingReview(productId);
    try {
      await reviewService.create({
        product: productId,
        ratings: reviewForm.ratings,
        comment: reviewForm.comment,
      });
      toast.success("Review submitted!");
      setReviewForm({ ratings: 5, comment: "" });
      if (order) {
        setOrder({ ...order });
      }
    } catch (error) {
      console.error("Error submitting review:", error);
      toast.error("Failed to submit review");
    } finally {
      setSubmittingReview(null);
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

  if (!order) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="text-center py-16">
            <h2 className="text-xl font-semibold text-dark mb-4">Order not found</h2>
            <Link href="/dashboard/orders" className="text-blue hover:underline">
              ← Back to Orders
            </Link>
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
            <h1 className="text-3xl font-bold text-dark mb-2">Order #{order.order_number}</h1>
            <p className="text-dark-4">
              Placed on {new Date(order.created_at).toLocaleDateString()}
            </p>
          </div>
          <div className="flex items-center gap-4">
            <span className={`px-4 py-2 rounded-full text-lg font-medium ${getStatusColor(order.status)}`}>
              {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
            </span>
            <Link
              href="/dashboard/orders"
              className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
            >
              ← Back
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Order Items */}
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-white rounded-xl border border-gray-3 overflow-hidden">
              <div className="bg-gray-50 p-4 border-b border-gray-3">
                <h2 className="font-semibold text-dark">Order Items</h2>
              </div>
              <div className="p-4 space-y-4">
                {order.items.map((item: OrderItem) => (
                  <div key={item.id} className="flex items-center gap-4">
                    <div className="w-20 h-20 relative bg-[#F6F7FB] rounded-lg overflow-hidden flex-shrink-0">
                      <Image
                        src={item.product_image || "/images/products/placeholder.jpg"}
                        alt={item.product_title}
                        fill
                        className="object-cover"
                      />
                    </div>
                    <div className="flex-1">
                      <Link href={`/products/${item.product_slug}`} className="text-dark font-medium hover:text-blue">
                        {item.product_title}
                      </Link>
                      <p className="text-dark-4 text-sm">
                        {item.color && `${item.color} • `}
                        {item.size && `${item.size} • `}
                        Qty: {item.quantity} × {formatPrice(parseFloat(item.price))}
                      </p>
                      
                      {/* Review Section */}
                      {(order.status === "delivered" || order.status === "paid") && (
                        <div className="mt-3 pt-3 border-t border-gray-2">
                          {item.has_review ? (
                            <div className="flex items-center gap-1">
                              <div className="w-6 h-6 rounded-full bg-blue text-white flex items-center justify-center">
                                <span className="text-xs font-medium">
                                  {(user?.first_name?.[0] || user?.email?.[0] || "U").toUpperCase()}
                                </span>
                              </div>
                              <span className="text-blue text-sm font-medium">Your Review</span>
                              <span className="text-dark-4 text-sm"> • </span>
                              {[...Array(5)].map((_, i) => (
                                <span key={i} style={{ color: i < (item.rating || 0) ? '#f97316' : '#d1d5db' }}>
                                  ★
                                </span>
                              ))}
                            </div>
                          ) : (
                            <details className="group">
                              <summary className="cursor-pointer text-sm text-blue hover:underline">
                                Write a Review
                              </summary>
                              <div className="mt-3 p-4 bg-gray-50 rounded-lg">
                                <div className="mb-3">
                                  <label className="block text-sm font-medium text-dark mb-1">Rating</label>
                                  <div className="flex items-center gap-2">
                                    <div className="flex gap-1">
                                      {[1, 2, 3, 4, 5].map((star) => (
                                        <button
                                          key={star}
                                          type="button"
                                          onClick={() => setReviewForm({ ...reviewForm, ratings: star })}
                                          className="text-2xl"
                                          style={{ color: star <= reviewForm.ratings ? '#f97316' : '#d1d5db' }}
                                        >
                                          ★
                                        </button>
                                      ))}
                                    </div>
                                    <span className="text-sm font-medium text-dark">{reviewForm.ratings}/5</span>
                                  </div>
                                </div>
                                <div className="mb-3">
                                  <label className="block text-sm font-medium text-dark mb-1">Review</label>
                                  <textarea
                                    value={reviewForm.comment}
                                    onChange={(e) => setReviewForm({ ...reviewForm, comment: e.target.value })}
                                    placeholder="Share your experience with this product..."
                                    className="w-full px-3 py-2 border border-gray-3 rounded-lg text-dark focus:outline-none focus:border-blue"
                                    rows={3}
                                  />
                                </div>
                                <button
                                  onClick={() => submitReview(item.product_id)}
                                  disabled={submittingReview === item.product_id}
                                  className="px-4 py-2 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
                                >
                                  {submittingReview === item.product_id ? "Submitting..." : "Submit Review"}
                                </button>
                              </div>
                            </details>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Order Summary */}
          <div>
            <div className="bg-white rounded-xl border border-gray-3 p-4">
              <h2 className="font-semibold text-dark mb-4">Order Summary</h2>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-dark-4">Subtotal</span>
                  <span className="text-dark">{formatPrice(parseFloat(order.subtotal || "0"))}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-dark-4">Shipping</span>
                  <span className="text-dark">{formatPrice(parseFloat(order.shipping_cost || "0"))}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-dark-4">Tax</span>
                  <span className="text-dark">{formatPrice(parseFloat(order.tax || "0"))}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-dark-4">Discount</span>
                  <span className="text-green">-{formatPrice(parseFloat(order.discount || "0"))}</span>
                </div>
                <div className="border-t border-gray-3 pt-3 flex justify-between">
                  <span className="font-semibold text-dark">Total</span>
                  <span className="text-xl font-bold text-blue">{formatPrice(parseFloat(order.total))}</span>
                </div>
              </div>
            </div>

            {/* Shipping Address */}
            {order.shipping_address && (
              <div className="bg-white rounded-xl border border-gray-3 p-4 mt-4">
                <h2 className="font-semibold text-dark mb-3">Shipping Address</h2>
                <p className="text-dark-4 text-sm whitespace-pre-line">{order.shipping_address}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}