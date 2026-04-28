"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { reviewService } from "@/services/reviewService";

export default function MyReviewsPage() {
  const { user, loading: authLoading, isCustomer } = useAuth();
  const [reviews, setReviews] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading && !isCustomer) {
      window.location.href = "/signin";
    }
  }, [authLoading, isCustomer]);

  useEffect(() => {
    if (isCustomer) {
      fetchReviews();
    }
  }, [isCustomer]);

  const fetchReviews = async () => {
    try {
      const data = await reviewService.getMyReviews();
      setReviews(data);
    } catch (error) {
      console.error("Error fetching reviews:", error);
    } finally {
      setLoading(false);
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
            <h1 className="text-3xl font-bold text-dark mb-2">My Reviews</h1>
            <p className="text-dark-4">Manage your product reviews</p>
          </div>
          <Link
            href="/dashboard"
            className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
          >
            ← Back to Dashboard
          </Link>
        </div>

        {reviews.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {reviews.map((review: any) => (
              <div key={review.id} className="bg-white rounded-xl border border-gray-3 p-6 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <span className="text-sm font-semibold bg-gray-100 text-gray-700 px-3 py-1 rounded-full">
                      {review.product_name || "Product"}
                    </span>
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${review.is_approved ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'}`}>
                      {review.is_approved ? "Approved" : "Pending"}
                    </span>
                  </div>
                  <div className="flex text-yellow mb-3">
                    {[1, 2, 3, 4, 5].map((star) => (
                      <span key={star} className={star <= review.rating ? "text-yellow" : "text-gray-3"}>
                        ★
                      </span>
                    ))}
                  </div>
                  <h3 className="font-semibold text-dark mb-2">{review.title || "Review"}</h3>
                  <p className="text-dark-4 text-sm mb-4 line-clamp-3">
                    {review.comment}
                  </p>
                </div>
                <div className="text-xs text-gray-500 pt-4 border-t border-gray-100">
                  {new Date(review.created_at).toLocaleDateString()}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-16 bg-white rounded-xl border border-gray-3">
            <span className="text-6xl block mb-4">⭐</span>
            <h3 className="text-xl font-semibold text-dark mb-2">No reviews yet</h3>
            <p className="text-dark-4 mb-6">You haven't reviewed any products yet.</p>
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
