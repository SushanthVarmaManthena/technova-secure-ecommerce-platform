"use client";
import { Swiper, SwiperSlide } from "swiper/react";
import { Autoplay, Pagination } from "swiper/modules";

// Import Swiper styles
import "swiper/css/pagination";
import "swiper/css";

import Image from "next/image";
import Link from "next/link";
import { HeroSlider } from "@/types/hero";

// Helper function to generate descriptive alt text
const generateAltText = (slider: HeroSlider): string => {
  if (slider?.product?.title) {
    return `${slider.product.title} - ${slider.title || 'Featured product'}`;
  }
  if (slider?.title) {
    return slider.title;
  }
  return "Featured product image";
};

// Helper function to get image source with fallback
const getImageSrc = (slider: HeroSlider): string => {
  return slider?.image || "/images/placeholder-product.jpg";
};

const HeroCarousal = ({ sliders }: { sliders: HeroSlider[] }) => {
  // Sort sliders by order field to ensure correct display sequence
  const sortedSliders = sliders?.sort((a, b) => a.order - b.order) || [];

  return (
    <Swiper
      spaceBetween={30}
      centeredSlides={true}
      autoplay={{
        delay: 2500,
        disableOnInteraction: false,
      }}
      pagination={{
        clickable: true,
      }}
      modules={[Autoplay, Pagination]}
      className="hero-carousel"
    >
      {sortedSliders.map((slider: HeroSlider, key: number) => (
        <SwiperSlide key={key}>
          <div className="flex flex-col-reverse items-center pt-6 sm:pt-0 sm:flex-row">
            <div className="max-w-[394px] py-10 sm:py-15 lg:py-24.5 pl-4 sm:pl-7.5 lg:pl-12.5">
              <div className="flex items-center gap-4 mb-5">
                <span className="block font-semibold text-heading-3 sm:text-[58px] text-blue">
                  {slider.product?.discounted_price ?
                    Math.round(((Number(slider.product.price) - Number(slider.product.discounted_price)) / Number(slider.product.price)) * 100)
                    : 0}%
                </span>
                <span className="block text-sm uppercase text-dark sm:text-xl sm:leading-6">
                  Sale
                  <br />
                  Off
                </span>
              </div>

              <h1 className="mb-3 text-xl font-semibold text-dark sm:text-3xl">
                <Link href={`/products/${slider?.product?.slug}`}>
                  {slider.title}
                </Link>
              </h1>

              <p className="text-base text-meta-3">
                {slider?.product?.short_description?.slice(0, 100)}
              </p>

              <Link
                href={`/products/${slider?.product?.slug}`}
                className="inline-flex py-3 mt-10 font-medium text-white duration-200 ease-out rounded-lg text-custom-sm bg-dark px-9 hover:bg-darkLight"
              >
                Shop Now
              </Link>
            </div>

            <div>
              <Image
                src={getImageSrc(slider)}
                alt={generateAltText(slider)}
                width={320}
                height={400}
                loading="eager"
              />
            </div>
          </div>
        </SwiperSlide>
      ))}
    </Swiper>
  );
};

export default HeroCarousal;
