"use client";
import { Swiper, SwiperSlide } from "swiper/react";
import { Autoplay, Navigation } from "swiper/modules";
import { Product } from "@/types/product";
import Image from "next/image";
import Link from "next/link";
import { formatPrice } from "@/utils/formatPrice";

// Import Swiper styles
import "swiper/css";
import "swiper/css/navigation";

interface FeaturedProductsSliderProps {
  products: Product[];
}

const FeaturedProductsSlider = ({ products }: FeaturedProductsSliderProps) => {
  if (!products || products.length === 0) {
    return (
      <div className="bg-white rounded-2xl border border-gray-2 p-6">
        <h3 className="text-lg font-semibold mb-4">Featured Products</h3>
        <p className="text-gray-500">No featured products available</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl border border-gray-2 overflow-hidden">
      <div className="p-6 border-b border-gray-2">
        <h3 className="text-lg font-semibold text-dark">Featured Products</h3>
      </div>
      
      <Swiper
        spaceBetween={20}
        slidesPerView={1}
        autoplay={{
          delay: 4000,
          disableOnInteraction: false,
          pauseOnMouseEnter: true,
        }}
        navigation={true}
        modules={[Autoplay, Navigation]}
        className="featured-products-slider"
      >
        {products.slice(0, 5).map((product) => {
          const defaultVariant = product?.variants?.find(
            (variant) => variant.is_default
          );
          
          return (
            <SwiperSlide key={product.id}>
              <div className="p-6">
                <div className="flex items-center gap-4">
                  <div className="flex-shrink-0">
                    <Link href={`/products/${product.slug}`}>
                      <Image
                        src={defaultVariant?.image || "/images/placeholder-product.jpg"}
                        alt={product.title || "Featured product"}
                        width={80}
                        height={80}
                        className="rounded-lg object-cover"
                      />
                    </Link>
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <h4 className="font-semibold text-dark text-sm mb-1 line-clamp-2">
                      <Link 
                        href={`/products/${product.slug}`}
                        className="hover:text-blue transition-colors"
                      >
                        {product.title}
                      </Link>
                    </h4>
                    
                    <p className="text-xs text-gray-600 mb-2 line-clamp-2">
                      {product.short_description}
                    </p>
                    
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        {product.discounted_price && (
                          <span className="text-xs line-through text-gray-400">
                            {formatPrice(Number(product.price))}
                          </span>
                        )}
                        <span className="font-semibold text-blue text-sm">
                          {formatPrice(Number(product.discounted_price) || Number(product.price))}
                        </span>
                      </div>
                      
                      {product.discounted_price && (
                        <span className="bg-red-100 text-red-600 text-xs px-2 py-1 rounded-full">
                          {Math.round(((Number(product.price) - Number(product.discounted_price)) / Number(product.price)) * 100)}% OFF
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            </SwiperSlide>
          );
        })}
      </Swiper>
    </div>
  );
};

export default FeaturedProductsSlider;