"use client";
import { Swiper, SwiperSlide } from "swiper/react";
import { Autoplay, Navigation, Pagination } from "swiper/modules";
import { PromoBanner } from "@/types/promotional";
import Image from "next/image";
import Link from "next/link";

// Import Swiper styles
import "swiper/css";
import "swiper/css/navigation";
import "swiper/css/pagination";

interface PromotionalSliderProps {
  banners: PromoBanner[];
  title?: string;
}

const PromotionalSlider = ({ banners, title = "Special Offers" }: PromotionalSliderProps) => {
  if (!banners || banners.length === 0) {
    return (
      <section className="py-12 overflow-hidden">
        <div className="w-full px-4 mx-auto max-w-7xl sm:px-8 xl:px-0">
          <h2 className="text-2xl font-bold text-dark mb-8 text-center">{title}</h2>
          <div className="text-center py-8">
            <p className="text-gray-500">No promotional offers available at the moment</p>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="py-12 overflow-hidden">
      <div className="w-full px-4 mx-auto max-w-7xl sm:px-8 xl:px-0">
        <h2 className="text-2xl font-bold text-dark mb-8 text-center">{title}</h2>
        
        <Swiper
          spaceBetween={30}
          slidesPerView={1}
          breakpoints={{
            640: {
              slidesPerView: 1,
              spaceBetween: 20,
            },
            1024: {
              slidesPerView: 2,
              spaceBetween: 30,
            },
          }}
          autoplay={{
            delay: 5000,
            disableOnInteraction: false,
            pauseOnMouseEnter: true,
          }}
          navigation={true}
          pagination={{ clickable: true }}
          modules={[Autoplay, Navigation, Pagination]}
          className="promotional-slider"
        >
          {banners.map((banner) => (
            <SwiperSlide key={banner.id}>
              <div 
                className="relative z-1 overflow-hidden rounded-2xl py-10 xl:py-16 px-4 sm:px-7.5 xl:px-10 min-h-[300px]"
                style={{ 
                  backgroundColor: banner.backgroundColor || '#F6F7FB',
                  color: banner.textColor || '#1C2434'
                }}
              >
                <div className={`${banner.rightAlign ? "text-right" : ""} relative z-10`}>
                  {banner.subtitle && (
                    <span className="block text-lg mb-1.5 font-medium">
                      {banner.subtitle}
                    </span>
                  )}
                  
                  <h3 className="font-bold text-xl lg:text-2xl xl:text-3xl mb-2.5">
                    {banner.title}
                  </h3>
                  
                  {banner.description ? (
                    <p className={`max-w-[285px] text-sm mb-4 ${banner.rightAlign ? "ml-auto" : ""}`}>
                      {banner.description}
                    </p>
                  ) : banner.discount ? (
                    <p className="text-lg font-semibold text-blue mb-4">
                      {banner.discount}
                    </p>
                  ) : null}
                  
                  <Link
                    href={banner.link}
                    className={`inline-flex font-medium text-sm text-white py-3 px-7 rounded-lg ease-out duration-200 ${
                      banner.buttonColor || "bg-blue hover:bg-blue-dark"
                    }`}
                  >
                    {banner.buttonText}
                  </Link>
                </div>
                
                {banner.imageUrl && (
                  <Image
                    src={banner.imageUrl}
                    alt={`${banner.title} promotional banner`}
                    className={`absolute top-1/2 -translate-y-1/2 ${
                      banner.rightAlign ? "left-3 sm:left-10" : "right-3 sm:right-8.5"
                    } -z-1 object-contain`}
                    width={200}
                    height={200}
                  />
                )}
              </div>
            </SwiperSlide>
          ))}
        </Swiper>
      </div>
    </section>
  );
};

export default PromotionalSlider;