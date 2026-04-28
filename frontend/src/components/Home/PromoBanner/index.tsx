import { contentService } from "@/services/contentService";
import LargePromoBanner from "./LargePromoBanner";
import SmallPromoBanner from "./SmallPromoBanner";
import { PromotionalContent } from "@/types/promotional";

const PromoBanner = async () => {
  let promotionalData: PromotionalContent;
  
  try {
    const banners = await contentService.getPromotionalBanners();
    
    // Organize banners by type
    const largeBanner = banners.find((banner: any) => banner.type === 'large');
    const smallBanners = banners.filter((banner: any) => banner.type === 'small').slice(0, 2);
    
    promotionalData = {
      largeBanner,
      smallBanners
    };
  } catch (error) {
    console.error("Error fetching promotional banners:", error);
    // Return empty data if API fails
    return (
      <section className="py-20 overflow-hidden">
        <div className="w-full px-4 mx-auto max-w-7xl sm:px-8 xl:px-0">
          <div className="text-center py-8">
            <p className="text-gray-500">Promotional offers are currently unavailable.</p>
          </div>
        </div>
      </section>
    );
  }

  // If no banners available, show message
  if (!promotionalData.largeBanner && (!promotionalData.smallBanners || promotionalData.smallBanners.length === 0)) {
    return (
      <section className="py-20 overflow-hidden">
        <div className="w-full px-4 mx-auto max-w-7xl sm:px-8 xl:px-0">
          <div className="text-center py-8">
            <p className="text-gray-500">No promotional offers available at the moment.</p>
          </div>
        </div>
      </section>
    );
  }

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