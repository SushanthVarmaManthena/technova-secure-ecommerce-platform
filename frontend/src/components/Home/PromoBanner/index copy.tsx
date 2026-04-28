import { contentService } from "@/services/contentService";
import LargePromoBanner from "./LargePromoBanner";
import SmallPromoBanner from "./SmallPromoBanner";
import { PromotionalContent } from "@/types/promotional";

const PromoBanner = async () => {
  const promotionalData: PromotionalContent = await contentService.getPromotionalBanners();

  return (
    <section className="py-20 overflow-hidden">
      <div className="w-full px-4 mx-auto max-w-7xl sm:px-8 xl:px-0">
        {/* Large Banner */}
        {promotionalData.largeBanner && (
          <LargePromoBanner
            imageUrl={promotionalData.largeBanner.imageUrl}
            subtitle={promotionalData.largeBanner.subtitle || ""}
            title={promotionalData.largeBanner.title}
            description={promotionalData.largeBanner.description || ""}
            link={promotionalData.largeBanner.link}
            buttonText={promotionalData.largeBanner.buttonText}
          />
        )}
        
        {/* Small Banners Grid */}
        {promotionalData.smallBanners && promotionalData.smallBanners.length > 0 && (
          <div className="grid gap-7.5 grid-cols-1 lg:grid-cols-2">
            {promotionalData.smallBanners.slice(0, 2).map((banner) => (
              <SmallPromoBanner
                key={banner.id}
                imageUrl={banner.imageUrl}
                subtitle={banner.subtitle || ""}
                title={banner.title}
                discount={banner.discount}
                description={banner.description}
                link={banner.link}
                buttonText={banner.buttonText}
                rightAlign={banner.rightAlign}
                buttonColor={banner.buttonColor}
              />
            ))}
          </div>
        )}
      </div>
    </section>
  );
};

export default PromoBanner;
