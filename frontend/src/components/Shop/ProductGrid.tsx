'use client';

import { useState, useCallback } from 'react';
import { Product } from '@/types/product';
import ProductItem from '@/components/Common/ProductItem';
import { productService } from '@/services/productService';

interface ProductGridProps {
  initialProducts: Product[];
  initialNextUrl: string | null;
  totalCount: number;
}

export default function ProductGrid({ initialProducts, initialNextUrl, totalCount }: ProductGridProps) {
  const [products, setProducts] = useState<Product[]>(initialProducts);
  const [nextUrl, setNextUrl] = useState<string | null>(initialNextUrl);
  const [isLoading, setIsLoading] = useState(false);

  const handleLoadMore = useCallback(async () => {
    if (!nextUrl || isLoading) return;

    setIsLoading(true);
    try {
      const newProducts = await productService.getMoreProducts(nextUrl);
      setProducts((prev) => [...prev, ...newProducts]);
      
      // Determine if there are more products by checking if we got a full page
      // The API response for next page will have the next URL if more products exist
      // We need to fetch the next URL info to know if there's more
      const response = await fetch(nextUrl);
      const data = await response.json();
      setNextUrl(data.next);
    } catch (error) {
      console.error('Error loading more products:', error);
    } finally {
      setIsLoading(false);
    }
  }, [nextUrl, isLoading]);

  const hasMore = nextUrl !== null;
  const displayedCount = products.length;

  return (
    <div>
      <div className="mb-4 text-sm text-dark-4">
        Showing {displayedCount} of {totalCount} products
      </div>
      
      {products.length > 0 ? (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-6">
            {products.map((product: Product) => (
              <ProductItem key={product.id} item={product} />
            ))}
          </div>
          
          {hasMore && (
            <div className="mt-10 text-center">
              <button
                onClick={handleLoadMore}
                disabled={isLoading}
                className={`inline-block bg-blue text-white px-8 py-3 rounded-lg text-base font-medium hover:bg-blue-dark transition-colors ${
                  isLoading ? 'opacity-50 cursor-not-allowed' : ''
                }`}
              >
                {isLoading ? 'Loading...' : 'Load More'}
              </button>
            </div>
          )}
        </>
      ) : (
        <div className="text-center py-20">
          <p className="text-xl text-dark-4">No products found</p>
        </div>
      )}
    </div>
  );
}
