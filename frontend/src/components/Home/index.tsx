import Newsletter from "../Common/Newsletter";
import BestSeller from "./BestSeller";
import Categories from "./Categories";
import CountDown from "./Countdown";
import Hero from "./Hero";
import FooterFeature from "./Hero/FooterFeature";
import NewArrival from "./NewArrivals";
import PromoBanner from "./PromoBanner";
import PromotionalSlider from "./PromotionalSlider";
import Testimonials from "./Testimonials";
import { contentService } from "@/services/contentService";

const Home = async () => {
  // Fetch promotional banners for the slider
  let promotionalData = [];
  
  try {
    promotionalData = await contentService.getFeaturedPromotions();
  } catch (error) {
    console.error("Error fetching featured promotions:", error);
    // Continue without promotional slider if API fails
  }

  return (
    <main>
      <Hero />
      <Categories />
      <NewArrival />
      <PromoBanner />
      <BestSeller />
      {/* Add PromotionalSlider as the 4th slider only if we have data */}
      {promotionalData && promotionalData.length > 0 && (
        <PromotionalSlider banners={promotionalData} title="Limited Time Offers" />
      )}
      <CountDown />
      <Testimonials />
      <Newsletter />
      <FooterFeature />
    </main>
  );
};

export default Home;
