import { getHeroBanners, getHeroSliders } from "@/get-api-data/hero";
import { getFeaturedProducts } from "@/get-api-data/product";
import { HeroBanner } from "@/types/hero";
import HeroBannerItem from "./HeroBannerItem";
import HeroCarousel from "./HeroCarousel";
import FeaturedProductsSlider from "./FeaturedProductsSlider";

const Hero = async () => {
  const data: HeroBanner[] = await getHeroBanners();
  const sliders = await getHeroSliders();
  const featuredProducts = await getFeaturedProducts();

  return (
    <section className="overflow-hidden pb-12 pt-40 bg-[#F7F7F7] ">
      <div className="w-full px-4 mx-auto max-w-7xl sm:px-8 xl:px-0">
        <div className="grid grid-cols-1 gap-5 xl:grid-cols-3">
          <div className="w-full xl:col-span-2">
            <div className="relative overflow-hidden bg-white border z-1 border-gray-2 rounded-2xl">
              <HeroCarousel sliders={sliders} />
            </div>
          </div>

          <div className="flex flex-col justify-between w-full gap-5 xl:col-span-1 sm:flex-row xl:flex-col">
            {/* Featured Products Slider */}
            <div className="w-full">
              <FeaturedProductsSlider products={featuredProducts} />
            </div>
            
            {/* Hero Banners */}
            {data.map((bannerItem: HeroBanner, key: number) => (
              <HeroBannerItem key={key} bannerItem={bannerItem} />
            ))}
          </div>
        </div>
      </div>
    </section>
  );
};

export default Hero;
