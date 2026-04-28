"use client";
import { Swiper, SwiperSlide } from "swiper/react";
import { Autoplay, Navigation, Pagination } from "swiper/modules";
import { Product } from "@/types/product";
import ProductItem from "./ProductItem";

// Import Swiper styles
import "swiper/css";
import "swiper/css/navigation";
import "swiper/css/pagination";

interface ProductSliderProps {
  products: Product[];
  title?: string;
  slidesPerView?: {
    mobile: number;
    tablet: number;
    desktop: number;
  };
  autoplay?: boolean;
  navigation?: boolean;
  pagination?: boolean;
  spaceBetween?: number;
  className?: string;
  showViewAll?: boolean;
  viewAllLink?: string;
}

const ProductSlider = ({
  products,
  title,
  slidesPerView = { mobile: 1, tablet: 2, desktop: 4 },
  autoplay = false,
  navigation = true,
  pagination = false,
  spaceBetween = 24,
  className = "",
  showViewAll = false,
  viewAllLink = "/shop"
}: ProductSliderProps) => {
  if (!products || products.length === 0) {
    return (
      <div className="text-center py-8">
        <p className="text-gray-500">No products available</p>
      </div>
    );
  }

  const swiperModules = [];
  if (autoplay) swiperModules.push(Autoplay);
  if (navigation) swiperModules.push(Navigation);
  if (pagination) swiperModules.push(Pagination);

  return (
    <div className={`product-slider ${className}`}>
      {title && (
        <div className="flex justify-between items-center mb-8">
          <h2 className="text-2xl font-bold text-dark">{title}</h2>
          {showViewAll && (
            <a
              href={viewAllLink}
              className="text-blue hover:text-blue-dark font-medium"
            >
              View All →
            </a>
          )}
        </div>
      )}
      
      <Swiper
        spaceBetween={spaceBetween}
        slidesPerView={slidesPerView.mobile}
        breakpoints={{
          640: {
            slidesPerView: slidesPerView.tablet,
            spaceBetween: spaceBetween,
          },
          1024: {
            slidesPerView: slidesPerView.desktop,
            spaceBetween: spaceBetween,
          },
        }}
        autoplay={autoplay ? {
          delay: 3000,
          disableOnInteraction: false,
          pauseOnMouseEnter: true,
        } : false}
        navigation={navigation}
        pagination={pagination ? { clickable: true } : false}
        modules={swiperModules}
        className="product-slider-swiper"
      >
        {products.map((product) => (
          <SwiperSlide key={product.id}>
            <ProductItem item={product} />
          </SwiperSlide>
        ))}
      </Swiper>
    </div>
  );
};

export default ProductSlider;