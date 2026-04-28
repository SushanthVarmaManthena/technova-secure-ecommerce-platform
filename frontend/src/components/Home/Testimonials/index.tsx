"use client";
import { Swiper, SwiperSlide } from "swiper/react";
import SingleItem from "./SingleItem";
import TestimonialsHeader from "./TestimonialsHeader";
import { useTestimonialSwiper } from "./useTestimonialSwiper";
import { contentService } from "@/services/contentService";
import { useEffect, useState } from "react";

// Import Swiper styles
import "swiper/css";
import "swiper/css/navigation";

const BREAKPOINTS = {
  0: { slidesPerView: 1 },
  1000: { slidesPerView: 2 },
  1200: { slidesPerView: 3 },
} as const;

const Testimonials = () => {
  const { sliderRef, handlePrev, handleNext, onSlideChange, currentIndex } =
    useTestimonialSwiper();
  
  const [testimonials, setTestimonials] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    const fetchTestimonials = async () => {
      try {
        const apiTestimonials = await contentService.getTestimonials();
        if (apiTestimonials && apiTestimonials.length > 0) {
          setTestimonials(apiTestimonials);
        } else {
          setError(true);
        }
      } catch (error) {
        console.error("Failed to fetch testimonials:", error);
        setError(true);
      } finally {
        setLoading(false);
      }
    };

    fetchTestimonials();
  }, []);

  if (loading) {
    return (
      <section className="pb-11.5">
        <div className="max-w-7xl w-full mx-auto px-4 sm:px-8 xl:px-0">
          <div className="text-center py-8">
            <p className="text-gray-500">Loading testimonials...</p>
          </div>
        </div>
      </section>
    );
  }

  if (error || !testimonials || testimonials.length === 0) {
    return (
      <section className="pb-11.5">
        <div className="max-w-7xl w-full mx-auto px-4 sm:px-8 xl:px-0">
          <div className="text-center py-8">
            <p className="text-gray-500">No testimonials available at the moment.</p>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="pb-11.5">
      <div className="max-w-7xl w-full mx-auto px-4 sm:px-8 xl:px-0">
        <div className="swiper testimonial-carousel common-carousel p-5">
          <TestimonialsHeader
            onPrev={handlePrev}
            onNext={handleNext}
            isPrevDisabled={currentIndex === 0}
            isNextDisabled={currentIndex === testimonials.length - 1}
          />

          <Swiper
            className="testimonial-swiper"
            ref={sliderRef}
            slidesPerView={3}
            spaceBetween={20}
            breakpoints={BREAKPOINTS}
            onSlideChange={onSlideChange}
          >
            {[
              ...testimonials,
              ...testimonials,
              ...testimonials,
            ].map((item, key) => (
              <SwiperSlide key={key}>
                <SingleItem testimonial={item} />
              </SwiperSlide>
            ))}
          </Swiper>
        </div>
      </div>
    </section>
  );
};

export default Testimonials;
