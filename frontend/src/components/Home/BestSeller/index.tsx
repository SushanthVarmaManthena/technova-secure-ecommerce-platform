import ProductSlider from "@/components/Common/ProductSlider";
import BestSellerSectionTitle from "./BestSellerSectionTitle";
import { getBestSellingProducts } from "@/get-api-data/product";
import type { Product } from "@/types/product";

const BestSeller = async () => {
  const bestSellProducts = await getBestSellingProducts();

  return (
    <section className="overflow-hidden">
      <div className="w-full px-4 mx-auto max-w-7xl sm:px-8 xl:px-0">
        <BestSellerSectionTitle />

        <ProductSlider
          products={bestSellProducts}
          slidesPerView={{ mobile: 1, tablet: 2, desktop: 3 }}
          autoplay={true}
          navigation={true}
          spaceBetween={30}
          className="best-seller-slider"
          showViewAll={true}
          viewAllLink="/shop-without-sidebar"
        />
      </div>
    </section>
  );
};

export default BestSeller;
