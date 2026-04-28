"use client";

import { useState, useEffect, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { formatPrice } from "@/utils/formatPrice";
import Link from "next/link";
import Image from "next/image";
import toast from "react-hot-toast";

type Category = {
  id: string;
  name: string;
  slug: string;
  image: string;
};

type ProductVariant = {
  color: string;
  size: string;
  image: string;
  is_default: boolean;
};

import { productService } from "@/services/productService";
import { categoryService } from "@/services/categoryService";
import AddToCartButton from "@/components/Common/AddToCartButton";
import { Product } from "@/types/product";

function ProductsContent() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [products, setProducts] = useState<Product[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState(searchParams.get("search") || "");
  const [selectedCategory, setSelectedCategory] = useState(searchParams.get("category") || "");
  const [priceRange, setPriceRange] = useState(searchParams.get("price") || "");
  const [sortBy, setSortBy] = useState(searchParams.get("sort") || "latest");

  useEffect(() => {
    async function fetchData() {
      try {
        const params: any = {};
        if (search) params.search = search;
        if (selectedCategory) params.category = selectedCategory;
        if (priceRange) params.price = priceRange;
        if (sortBy) params.sort = sortBy;

        const [productsData, categoriesData] = await Promise.all([
          productService.getAll(params),
          categoryService.getAll()
        ]);

        setProducts(productsData.products || productsData || []);
        setCategories(categoriesData.categories || categoriesData || []);
      } catch (error) {
        console.error("Failed to fetch products:", error);
        toast.error("Failed to load products");
      } finally {
        setLoading(false);
      }
    }

    fetchData();
  }, [search, selectedCategory, priceRange, sortBy]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const params = new URLSearchParams(searchParams.toString());
    if (search) {
      params.set("search", search);
    } else {
      params.delete("search");
    }
    router.push(`/products?${params.toString()}`);
  };

  const handleCategoryChange = (slug: string) => {
    const params = new URLSearchParams(searchParams.toString());
    if (slug) {
      params.set("category", slug);
    } else {
      params.delete("category");
    }
    router.push(`/products?${params.toString()}`);
  };

  const handleSortChange = (sort: string) => {
    setSortBy(sort);
    const params = new URLSearchParams(searchParams.toString());
    params.set("sort", sort);
    router.push(`/products?${params.toString()}`);
  };

  const priceRanges = [
    { label: "All Prices", value: "" },
    { label: "Under $50", value: "0-50" },
    { label: "$50 - $100", value: "50-100" },
    { label: "$100 - $200", value: "100-200" },
    { label: "$200 - $500", value: "200-500" },
    { label: "Over $500", value: "500+" },
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
      </div>
    );
  }

  return (
    <section className="pb-20">
      <div className="container">
        <div className="text-center mb-10">
          <h2 className="font-bold text-3xl md:text-4xl text-dark mb-4">
            All Products
          </h2>
          <p className="text-dark-4 max-w-xl mx-auto">
            Browse our complete collection of products
          </p>
        </div>

        {/* Filters */}
        <div className="bg-white rounded-xl border border-gray-3 p-6 mb-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {/* Search */}
            <form onSubmit={handleSearch} className="relative">
              <input
                type="text"
                placeholder="Search products..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
              />
              <button type="submit" className="absolute right-2 top-1/2 -translate-y-1/2 text-dark-4 hover:text-blue">
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </button>
            </form>

            {/* Category Filter */}
            <select
              value={selectedCategory}
              onChange={(e) => handleCategoryChange(e.target.value)}
              className="px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
            >
              <option value="">All Categories</option>
              {categories.map((cat) => (
                <option key={cat.id} value={cat.slug}>
                  {cat.name}
                </option>
              ))}
            </select>

            {/* Price Filter */}
            <select
              value={priceRange}
              onChange={(e) => {
                setPriceRange(e.target.value);
                const params = new URLSearchParams(searchParams.toString());
                if (e.target.value) {
                  params.set("price", e.target.value);
                } else {
                  params.delete("price");
                }
                router.push(`/products?${params.toString()}`);
              }}
              className="px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
            >
              {priceRanges.map((range) => (
                <option key={range.value} value={range.value}>
                  {range.label}
                </option>
              ))}
            </select>

            {/* Sort */}
            <select
              value={sortBy}
              onChange={(e) => handleSortChange(e.target.value)}
              className="px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
            >
              <option value="latest">Latest</option>
              <option value="price-low">Price: Low to High</option>
              <option value="price-high">Price: High to Low</option>
              <option value="popular">Most Popular</option>
            </select>
          </div>
        </div>

        {/* Active Filters */}
        {(search || selectedCategory || priceRange) && (
          <div className="flex flex-wrap gap-2 mb-6">
            {search && (
              <span className="px-3 py-1 bg-blue/10 text-blue rounded-full text-sm flex items-center gap-2">
                Search: {search}
                <button onClick={() => { setSearch(""); router.push(`/products`); }}>×</button>
              </span>
            )}
            {selectedCategory && (
              <span className="px-3 py-1 bg-blue/10 text-blue rounded-full text-sm flex items-center gap-2">
                Category: {selectedCategory}
                <button onClick={() => handleCategoryChange("")}>×</button>
              </span>
            )}
            {priceRange && (
              <span className="px-3 py-1 bg-blue/10 text-blue rounded-full text-sm flex items-center gap-2">
                Price: {priceRange}
                <button onClick={() => { setPriceRange(""); const params = new URLSearchParams(searchParams.toString()); params.delete("price"); router.push(`/products?${params.toString()}`); }}>×</button>
              </span>
            )}
          </div>
        )}

        {/* Results Count */}
        <p className="text-dark-4 mb-6">{products.length} products found</p>

        {/* Products Grid */}
        {products.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {products.map((product) => (
              <div key={product.id} className="group">
                <div className="relative overflow-hidden border border-gray-3 rounded-xl bg-[#F6F7FB] mb-4">
                  <Link href={`/products/${product.slug}`}>
                    <div className="aspect-square relative">
                      <Image
                        src={product.variants?.[0]?.image || "/images/products/placeholder.jpg"}
                        alt={product.title}
                        fill
                        className="object-cover"
                      />
                    </div>
                  </Link>
                  <div className="absolute top-2 right-2">
                    {product.stock_quantity < 1 ? (
                      <span className="px-2 py-1 text-xs font-medium text-white bg-red-500 rounded-full">
                        Out of Stock
                      </span>
                    ) : product.discounted_price ? (
                      <span className="px-2 py-1 text-xs font-medium text-white bg-blue rounded-full">
                        SALE
                      </span>
                    ) : null}
                  </div>
                  <div className="absolute left-0 bottom-0 translate-y-full w-full flex items-center justify-center gap-2 pb-5 ease-linear duration-200 group-hover:translate-y-0">
                    <AddToCartButton
                      product={product}
                      size="sm"
                      className="text-sm"
                    />
                  </div>
                </div>
                <h3 className="font-semibold text-dark text-sm mb-1 line-clamp-1">
                  <Link href={`/products/${product.slug}`} className="hover:text-blue">
                    {product.title}
                  </Link>
                </h3>
                <div className="flex items-center gap-2">
                  {product.discounted_price && (
                    <span className="line-through text-dark-4 text-sm">
                      {formatPrice(Number(product.price))}
                    </span>
                  )}
                  <span className="text-dark font-medium">
                    {formatPrice(Number(product.discounted_price || product.price))}
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-20">
            <p className="text-xl text-dark-4 mb-4">No products found</p>
            <button
              onClick={() => { setSearch(""); setSelectedCategory(""); setPriceRange(""); router.push("/products"); }}
              className="px-6 py-2 bg-blue text-white rounded-lg hover:bg-blue-dark"
            >
              Clear Filters
            </button>
          </div>
        )}
      </div>
    </section>
  );
}

export default function ProductsPage() {
  return (
    <Suspense fallback={
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
      </div>
    }>
      <ProductsContent />
    </Suspense>
  );
}