"use client";

import { useState, useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import { HeartIcon } from "@heroicons/react/24/outline";
import { formatPrice } from "@/utils/formatPrice";
import { calculateDiscountPercentage } from "@/utils/calculateDiscountPercentage";
import toast from "react-hot-toast";
import { useAuth } from "@/app/context/AuthContext";
import { isInLocalWishlist, toggleLocalWishlist } from "@/lib/localStorage";
import { Product, ProductVariant } from "@/types/product";
import { wishlistService } from "@/services/wishlistService";
import AddToCartButton from "@/components/Common/AddToCartButton";
import VariantSelector from "@/components/Common/VariantSelector";
import { useDispatch } from "react-redux";
import { AppDispatch } from "@/redux/store";
import { setWishlistItems as setReduxWishlistItems } from "@/redux/features/wishlist-slice";

type RelatedProduct = {
  id: string;
  title: string;
  slug: string;
  price: number | string;
  discounted_price: number | string | null;
  variants?: { image: string }[];
};

export default function ProductDetailsClient({
  product,
  relatedProducts
}: {
  product: Product;
  relatedProducts: RelatedProduct[];
}) {
  const { user } = useAuth();
  const dispatch = useDispatch<AppDispatch>();

  const [selectedVariant, setSelectedVariant] = useState<ProductVariant | undefined>(
    product.variants?.find(v => v.is_default) || product.variants?.[0]
  );
  const [selectedImage, setSelectedImage] = useState(selectedVariant?.image || "");
  const [isInWishlist, setIsInWishlist] = useState(false);

  useEffect(() => {
    if (selectedVariant) {
      setSelectedImage(selectedVariant.image);
    }
    fetchWishlistStatus();
  }, [selectedVariant, product.id]);

  const fetchWishlistStatus = async () => {
    try {
      if (!user) {
        // Offline: check local wishlist
        setIsInWishlist(isInLocalWishlist(product.id));
        return;
      }
      const inWishlist = await wishlistService.isInWishlist(product.id);
      setIsInWishlist(inWishlist);
    } catch (error) {
      console.error("Error fetching wishlist status:", error);
    }
  };

  const toggleWishlist = async () => {
    try {
      if (!user) {
        const { action } = toggleLocalWishlist(product.id);
        setIsInWishlist(action === "added");
        toast.success(action === "added" ? "Added to wishlist" : "Removed from wishlist");
        return;
      }
      
      const result = await wishlistService.toggleItem(product.id);
      const updatedItems = result.items || [];
      dispatch(setReduxWishlistItems(updatedItems));
      setIsInWishlist(result.action === "added");
      toast.success(result.action === "added" ? "Added to wishlist" : "Removed from wishlist");
    } catch (error) {
      console.error("Error toggling wishlist:", error);
      toast.error("Failed to update wishlist");
    }
  };

return (
    <section className="pb-20">
      <div className="container">
        {/* Breadcrumb */}
        <div className="flex items-center gap-2 text-sm text-dark-4 mb-6">
          <Link href="/products" className="hover:text-blue">
            Products
          </Link>
          <span>/</span>
          <span className="text-dark">{product.title}</span>
        </div>

        {/* Product Info */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-16">
          {/* Images */}
          <div className="space-y-4">
            <div className="relative aspect-square bg-[#F6F7FB] rounded-xl overflow-hidden">
              <Image
                src={selectedImage || "/images/products/placeholder.jpg"}
                alt={product.title}
                fill
                className="object-cover"
              />
            </div>
            {product.variants && product.variants.length > 1 && (
              <div className="flex gap-3 overflow-x-auto pb-2">
                {product.variants.map((variant) => (
                  <button
                    key={variant.id}
                    onClick={() => setSelectedVariant(variant)}
                    className={`relative w-20 h-20 flex-shrink-0 rounded-lg overflow-hidden border-2 ${
                      selectedVariant?.id === variant.id ? "border-blue" : "border-transparent"
                    }`}
                  >
                    <Image
                      src={variant.image || "/images/products/placeholder.jpg"}
                      alt={variant.color || ""}
                      fill
                      className="object-cover"
                    />
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Details */}
          <div>
            <h1 className="text-3xl font-bold text-dark mb-2">{product.title}</h1>
            
            {/* Rating */}
            <div className="flex items-center gap-3 mb-4">
              <div className="flex items-center gap-1">
                {[...Array(5)].map((_, i) => (
                  <span
                    key={i}
                    className="text-lg"
                    style={{ color: i < Math.round(product.avg_rating || 0) ? '#f97316' : '#d1d5db' }}
                  >
                    ★
                  </span>
                ))}
              </div>
              <span className="text-dark-4">
                ({product.total_reviews} reviews)
              </span>
            </div>

            {/* Price */}
            <div className="mb-6">
              {product.discounted_price ? (
                <div className="flex items-center gap-3">
                  <span className="text-3xl font-bold text-blue">
                    {formatPrice(Number(product.discounted_price))}
                  </span>
                  <span className="text-xl text-dark-4 line-through">
                    {formatPrice(Number(product.price))}
                  </span>
                  <span className="bg-red-100 text-red-700 text-sm px-2 py-1 rounded-full">
                    -{calculateDiscountPercentage(Number(product.price), Number(product.discounted_price))}%
                  </span>
                </div>
              ) : (
                <span className="text-3xl font-bold text-dark">
                  {formatPrice(Number(product.price))}
                </span>
              )}
            </div>

            {/* Short Description */}
            {product.short_description && (
              <p className="text-dark-4 mb-6">{product.short_description}</p>
            )}

            {/* Variant Selector */}
            {selectedVariant && (
              <VariantSelector
                selectedVariant={selectedVariant}
                onVariantChange={setSelectedVariant}
                variants={product.variants || []}
              />
            )}

            {/* Actions */}
            <div className="flex gap-4 mt-8">
              <AddToCartButton
                product={product}
                variant={selectedVariant}
              />
              <button
                onClick={toggleWishlist}
                className={`p-4 border rounded-xl transition-colors ${
                  isInWishlist
                    ? "bg-red-50 border-red-200 text-red-500"
                    : "border-gray-3 text-dark hover:border-red-300 hover:text-red-400"
                }`}
              >
                <HeartIcon className="w-6 h-6" />
              </button>
            </div>

            {/* Description */}
            {product.description && (
              <div className="mt-8 pt-8 border-t border-gray-3">
                <h2 className="font-semibold text-dark mb-4">Description</h2>
                <div 
                  className="prose prose-sm max-w-none text-dark-4"
                  dangerouslySetInnerHTML={{ __html: product.description }}
                />
              </div>
            )}
          </div>
        </div>

        {/* Reviews Section */}
        {product.reviews && product.reviews.length > 0 && (
          <div className="mb-16">
            <h2 className="text-2xl font-bold text-dark mb-6">Customer Reviews</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {product.reviews.slice(0, 6).map((review) => (
                <div key={review.id} className="bg-white border border-gray-3 rounded-xl p-4">
                  <div className="flex items-start gap-3 mb-3">
                    {/* User Avatar */}
                    <div className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${
                      user && user.email === review.user.email 
                        ? "bg-blue text-white" 
                        : "bg-gray-200 text-dark"
                    }`}>
                      {review.user.image ? (
                        <Image
                          src={review.user.image}
                          alt={review.user.first_name}
                          width={40}
                          height={40}
                          className="rounded-full object-cover"
                        />
                      ) : (
                        <span className="font-semibold text-sm">
                          {(review.user.first_name?.[0] || review.user.email[0]).toUpperCase()}
                        </span>
                      )}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <span className={`font-medium ${
                          user && user.email === review.user.email 
                            ? "text-blue" 
                            : "text-dark"
                        }`}>
                          {review.user.first_name && review.user.last_name 
                            ? `${review.user.first_name} ${review.user.last_name}`
                            : review.user.email.split('@')[0]}
                        </span>
                        {user && user.email === review.user.email && (
                          <span className="bg-blue text-white text-xs px-2 py-0.5 rounded-full font-medium">
                            You
                          </span>
                        )}
                      </div>
                      <div className="flex items-center gap-1">
                        {[...Array(5)].map((_, i) => (
                          <span
                            key={i}
                            className="text-sm"
                            style={{ color: i < review.ratings ? '#f97316' : '#d1d5db' }}
                          >
                            ★
                          </span>
                        ))}
                        <span className="text-dark-4 text-sm ml-1">{review.ratings}/5</span>
                      </div>
                    </div>
                  </div>
                  <p className="text-dark-4 text-sm">{review.comment}</p>
                  <p className="text-dark-4 text-xs mt-2">
                    {new Date(review.created_at).toLocaleDateString()}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Related Products */}
        {relatedProducts.length > 0 && (
          <div className="mb-16">
            <h2 className="text-2xl font-bold text-dark mb-6">Related Products</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
              {relatedProducts.map((relatedProduct) => (
                <div key={relatedProduct.id} className="group">
                  <div className="relative overflow-hidden border border-gray-3 rounded-xl bg-[#F6F7FB] mb-4">
                    <Link href={`/products/${relatedProduct.slug}`}>
                      <div className="aspect-square relative">
                        <Image
                          src={relatedProduct.variants?.[0]?.image || "/images/products/placeholder.jpg"}
                          alt={relatedProduct.title}
                          fill
                          className="object-cover"
                        />
                      </div>
                    </Link>
                  </div>
                  <h3 className="font-semibold text-dark text-sm mb-1 line-clamp-1">
                    <Link href={`/products/${relatedProduct.slug}`} className="hover:text-blue">
                      {relatedProduct.title}
                    </Link>
                  </h3>
                  <div className="flex items-center gap-2">
                    {relatedProduct.discounted_price && (
                      <span className="line-through text-dark-4 text-sm">
                        {formatPrice(Number(relatedProduct.price))}
                      </span>
                    )}
                    <span className="text-dark font-medium">
                      {formatPrice(Number(relatedProduct.discounted_price || relatedProduct.price))}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
