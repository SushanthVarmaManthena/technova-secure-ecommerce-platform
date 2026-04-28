import { getAllProducts } from "@/get-api-data/product";
import ProductItem from "@/components/Common/ProductItem";
import { Product } from "@/types/product";

export const metadata = {
  title: "Shop Without Sidebar - Technova Electronics",
  description: "Browse our shop",
};

export default async function ShopWithoutSidebarPage() {
  const products = await getAllProducts();

  return (
    <section className="pb-20">
      <div className="container">
        <div className="text-center mb-10">
          <h2 className="font-bold text-3xl md:text-4xl text-dark mb-4">
            Shop
          </h2>
          <p className="text-dark-4 max-w-xl mx-auto">
            Browse our collection of products
          </p>
        </div>

        {products.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {products.map((product: Product) => (
              <ProductItem key={product.id} item={product} />
            ))}
          </div>
        ) : (
          <div className="text-center py-20">
            <p className="text-xl text-dark-4">No products found</p>
          </div>
        )}
      </div>
    </section>
  );
}
