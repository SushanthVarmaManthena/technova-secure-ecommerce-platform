"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { formatPrice } from "@/utils/formatPrice";
import { adminProductService } from "@/services/adminProductService";

export default function AdminProductsPage() {
  const { loading: authLoading, isAdmin } = useAuth();
  const [products, setProducts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);

  useEffect(() => {
    if (!authLoading && !isAdmin) {
      window.location.href = "/signin";
    }
  }, [authLoading, isAdmin]);

  useEffect(() => {
    if (isAdmin) {
      fetchProducts(1);
    }
  }, [isAdmin]);

  const fetchProducts = async (pageNum: number = 1) => {
    try {
      if (pageNum === 1) {
        setLoading(true);
      } else {
        setLoadingMore(true);
      }
      const data = await adminProductService.getProducts(pageNum);
      const newProducts = data.results || [];
      
      if (pageNum === 1) {
        setProducts(newProducts);
      } else {
        setProducts(prev => [...prev, ...newProducts]);
      }
      
      setHasMore(data.next !== null);
      setPage(pageNum);
    } catch (error) {
      console.error("Error fetching admin products:", error);
    } finally {
      setLoading(false);
      setLoadingMore(false);
    }
  };

  const loadMore = () => {
    if (!loadingMore && hasMore) {
      fetchProducts(page + 1);
    }
  };

  const deleteProduct = async (id: string) => {
    if (!confirm("Are you sure you want to delete this product?")) return;
    try {
      await adminProductService.deleteProduct(id);
      setProducts(products.filter(p => p.id !== id));
    } catch (error) {
      console.error("Error deleting product:", error);
      alert("Failed to delete product.");
    }
  };

  if (authLoading || loading) {
    return (
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-dark mb-2">Products Management</h1>
          <p className="text-dark-4">View and manage all store products</p>
        </div>
        <div className="flex gap-4">
          <Link
            href="/admin/dashboard"
            className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
          >
            ← Back
          </Link>
          <Link
            href="/admin/products/new"
            className="px-4 py-2 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors"
          >
            + Add Product
          </Link>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-3 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-3">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Product</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Category</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Price</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Stock</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-dark-4 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-3">
              {products.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-6 py-12 text-center text-dark-4">
                    No products found.
                  </td>
                </tr>
              ) : (
                products.map((product) => (
                  <tr key={product.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        <div className="flex-shrink-0 h-10 w-10 relative bg-gray-200 rounded">
                          {product.images && product.images.length > 0 && (
                            <img src={product.images[0].image} alt={product.name} className="h-10 w-10 rounded object-cover" />
                          )}
                        </div>
                        <div className="ml-4">
                          <div className="text-sm font-medium text-dark">{product.name}</div>
                          <div className="text-sm text-dark-4">{product.sku || 'No SKU'}</div>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-dark">
                      {product.category?.name || "Uncategorized"}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-dark font-medium">
                      {formatPrice(product.price)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${product.stock > 10 ? 'bg-green-100 text-green-800' : product.stock > 0 ? 'bg-yellow-100 text-yellow-800' : 'bg-red-100 text-red-800'}`}>
                        {product.stock} in stock
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <Link href={`/admin/products/${product.id}`} className="text-blue hover:text-blue-dark mr-4">Edit</Link>
                      <button onClick={() => deleteProduct(product.id)} className="text-red hover:text-red-dark">Delete</button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        
        {hasMore && (
          <div className="flex justify-center py-4">
            <button
              onClick={loadMore}
              disabled={loadingMore}
              className="px-6 py-2 bg-gray-100 text-dark rounded-lg hover:bg-gray-200 transition-colors disabled:opacity-50"
            >
              {loadingMore ? "Loading..." : "Load More"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
