import { getAllProducts } from "@/get-api-data/product";
import { getCategories } from "@/get-api-data/category";
import ProductItem from "@/components/Common/ProductItem";
import ProductGrid from "@/components/Shop/ProductGrid";
import Link from "next/link";
import { Category } from "@/types/category";
import { Product } from "@/types/product";
import { productService } from "@/services/productService";

export const metadata = {
  title: "Shop - Technova Electronics",
  description: "Browse our shop with sidebar",
};

type SearchParams = {
  category?: string | string[];
  price?: string | string[];
  search?: string | string[];
  sort?: string | string[];
};

type PageProps = {
  searchParams?: Promise<SearchParams>;
};

const getParamValue = (value?: string | string[]) =>
  Array.isArray(value) ? value[0] : value || "";

const buildSearchHref = (
  searchParams: SearchParams | undefined,
  updates: Record<string, string | null>
) => {
  const params = new URLSearchParams();
  if (searchParams) {
    Object.entries(searchParams).forEach(([key, value]) => {
      const paramValue = getParamValue(value);
      if (paramValue) {
        params.set(key, paramValue);
      }
    });
  }

  Object.entries(updates).forEach(([key, value]) => {
    if (!value) {
      params.delete(key);
      return;
    }
    params.set(key, value);
  });

  const query = params.toString();
  return query ? `/shop-with-sidebar?${query}` : "/shop-with-sidebar";
};

export default async function ShopWithSidebarPage({ searchParams }: PageProps) {
  const resolvedParams = await searchParams;
  const activeCategory = getParamValue(resolvedParams?.category);
  const activePrice = getParamValue(resolvedParams?.price);
  const activeSearch = getParamValue(resolvedParams?.search);
  const activeSort = getParamValue(resolvedParams?.sort);

  const apiParams: Record<string, string> = {};
  if (activeCategory) apiParams.category = activeCategory;
  if (activePrice) apiParams.price = activePrice;
  if (activeSearch) apiParams.search = activeSearch;
  if (activeSort) apiParams.sort = activeSort;

  const products = await getAllProducts(apiParams);
  const categories = await getCategories();

  // Fetch products with pagination info
  const paginatedResponse = await productService.getAllWithPagination(apiParams);
  const initialProducts = paginatedResponse.results;
  const nextUrl = paginatedResponse.next;
  const totalCount = paginatedResponse.count;

  const priceRanges = [
    { label: "All Prices", value: "" },
    { label: "Under $50", value: "0-50" },
    { label: "$50 - $100", value: "50-100" },
    { label: "$100 - $200", value: "100-200" },
    { label: "$200 - $500", value: "200-500" },
    { label: "Over $500", value: "500+" },
  ];

  const sortOptions = [
    { label: "Default", value: "" },
    { label: "Price: Low to High", value: "price_low" },
    { label: "Price: High to Low", value: "price_high" },
    { label: "Newest", value: "newest" },
    { label: "Most Popular", value: "popular" },
  ];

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

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl border border-gray-3 p-6 sticky top-24">
              {/* Categories */}
              <div className="mb-8">
                <h3 className="font-semibold text-lg text-dark mb-4">Categories</h3>
                <ul className="space-y-2">
                  <li>
                    <Link
                      href={buildSearchHref(resolvedParams, { category: null })}
                      className={`transition-colors ${
                        activeCategory
                          ? "text-dark-4 hover:text-blue"
                          : "text-blue"
                      }`}
                    >
                      All Products
                    </Link>
                  </li>
                  {categories.map((category: Category) => (
                    <li key={category.id}>
                      <Link
                        href={buildSearchHref(resolvedParams, {
                          category: category.slug,
                        })}
                        className={`transition-colors ${
                          activeCategory === category.slug
                            ? "text-blue"
                            : "text-dark-4 hover:text-blue"
                        }`}
                      >
                        {category.name}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Price Filter */}
              <div className="mb-8">
                <h3 className="font-semibold text-lg text-dark mb-4">Price Range</h3>
                <ul className="space-y-2">
                  {priceRanges.map((range) => (
                    <li key={range.label}>
                      <Link
                        href={buildSearchHref(resolvedParams, {
                          price: range.value || null,
                        })}
                        className={`transition-colors ${
                          activePrice === range.value ||
                          (!activePrice && range.value === "")
                            ? "text-blue"
                            : "text-dark-4 hover:text-blue"
                        }`}
                      >
                        {range.label}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Sort Filter */}
              <div className="mb-8">
                <h3 className="font-semibold text-lg text-dark mb-4">Sort By</h3>
                <ul className="space-y-2">
                  {sortOptions.map((option) => (
                    <li key={option.label}>
                      <Link
                        href={buildSearchHref(resolvedParams, {
                          sort: option.value || null,
                        })}
                        className={`transition-colors ${
                          activeSort === option.value ||
                          (!activeSort && option.value === "")
                            ? "text-blue"
                            : "text-dark-4 hover:text-blue"
                        }`}
                      >
                        {option.label}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Featured Products */}
              <div>
                <h3 className="font-semibold text-lg text-dark mb-4">Featured</h3>
                <div className="space-y-4">
                  {products.slice(0, 3).map((product: Product) => (
                    <div key={product.id} className="flex gap-3">
                      <div className="w-16 h-16 relative bg-[#F6F7FB] rounded-lg overflow-hidden flex-shrink-0">
                        {product.variants?.[0]?.image && (
                          <img
                            src={product.variants[0].image}
                            alt={product.title}
                            className="w-full h-full object-cover"
                          />
                        )}
                      </div>
                      <div>
                        <Link
                          href={`/products/${product.slug}`}
                          className="font-medium text-dark text-sm hover:text-blue line-clamp-1"
                        >
                          {product.title}
                        </Link>
                        <p className="text-blue font-medium text-sm">
                          ${Number(product.discounted_price) || Number(product.price)}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Products Grid */}
          <div className="lg:col-span-3">
            {/* Search bar */}
            <form method="GET" action="/shop-with-sidebar" className="mb-6">
              {activeCategory && <input type="hidden" name="category" value={activeCategory} />}
              {activePrice && <input type="hidden" name="price" value={activePrice} />}
              {activeSort && <input type="hidden" name="sort" value={activeSort} />}
              <div className="flex gap-2">
                <input
                  type="text"
                  name="search"
                  defaultValue={activeSearch}
                  placeholder="Search products..."
                  className="flex-1 border border-gray-3 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-blue"
                />
                <button
                  type="submit"
                  className="bg-blue text-white px-4 py-2 rounded-lg text-sm hover:bg-blue-dark transition-colors"
                >
                  Search
                </button>
                {activeSearch && (
                  <Link
                    href={buildSearchHref(resolvedParams, { search: null })}
                    className="border border-gray-3 text-dark-4 px-4 py-2 rounded-lg text-sm hover:border-blue hover:text-blue transition-colors"
                  >
                    Clear
                  </Link>
                )}
              </div>
            </form>
            {initialProducts.length > 0 ? (
              <ProductGrid
                initialProducts={initialProducts}
                initialNextUrl={nextUrl}
                totalCount={totalCount}
              />
            ) : (
              <div className="text-center py-20">
                <p className="text-xl text-dark-4">No products found</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
