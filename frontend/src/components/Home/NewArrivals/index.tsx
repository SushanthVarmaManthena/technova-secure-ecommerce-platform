import ProductSlider from "@/components/Common/ProductSlider";
import NewArrivalTitle from "./NewArrivalTitle";
import { getNewArrivalsProduct } from "@/get-api-data/product";
import type { Product } from "@/types/product";

const NewArrival = async () => {
  const newProducts = await getNewArrivalsProduct();
  const products: Product[] = Array.isArray(newProducts) ? newProducts : (newProducts?.results ?? []);
  
  return (
    <section className="overflow-hidden pt-15">
      <div className="max-w-7xl w-full mx-auto px-4 sm:px-8 xl:px-0">
        <NewArrivalTitle />

        <ProductSlider
          products={products}
          slidesPerView={{ mobile: 1, tablet: 2, desktop: 4 }}
          navigation={true}
          pagination={true}
          spaceBetween={30}
          className="new-arrivals-slider"
        />
      </div>
    </section>
  );
};

export default NewArrival;
