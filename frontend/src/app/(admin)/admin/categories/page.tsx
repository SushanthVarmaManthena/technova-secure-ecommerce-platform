"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { adminCategoryService } from "@/services/adminCategoryService";

export default function AdminCategoriesPage() {
  const { loading: authLoading, isAdmin } = useAuth();
  const [categories, setCategories] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading && !isAdmin) {
      window.location.href = "/signin";
    }
  }, [authLoading, isAdmin]);

  useEffect(() => {
    if (isAdmin) {
      fetchCategories();
    }
  }, [isAdmin]);

  const fetchCategories = async () => {
    try {
      const data = await adminCategoryService.getCategories();
      setCategories(data);
    } catch (error) {
      console.error("Error fetching admin categories:", error);
    } finally {
      setLoading(false);
    }
  };

  const deleteCategory = async (id: string) => {
    if (!confirm("Are you sure you want to delete this category?")) return;
    try {
      await adminCategoryService.deleteCategory(id);
      setCategories(categories.filter(c => c.id !== id));
    } catch (error) {
      console.error("Error deleting category:", error);
      alert("Failed to delete category.");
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
          <h1 className="text-3xl font-bold text-dark mb-2">Categories Management</h1>
          <p className="text-dark-4">Organize your store catalog</p>
        </div>
        <div className="flex gap-4">
          <Link
            href="/admin/dashboard"
            className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
          >
            ← Back
          </Link>
          <Link href="/admin/categories/new" className="px-4 py-2 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors">
            + Add Category
          </Link>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-3 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-3">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Category</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Slug</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Status</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-dark-4 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-3">
              {categories.length === 0 ? (
                <tr>
                  <td colSpan={4} className="px-6 py-12 text-center text-dark-4">
                    No categories found.
                  </td>
                </tr>
              ) : (
                categories.map((category) => (
                  <tr key={category.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        <div className="flex-shrink-0 h-10 w-10 relative bg-gray-200 rounded">
                          {category.image && (
                            <img src={category.image} alt={category.name} className="h-10 w-10 rounded object-cover" />
                          )}
                        </div>
                        <div className="ml-4">
                          <div className="text-sm font-medium text-dark">{category.name}</div>
                          {category.parent && <div className="text-xs text-dark-4">Child of: {category.parent.name}</div>}
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-dark-4">
                      /{category.slug}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${category.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                        {category.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <Link href={`/admin/categories/${category.id}`} className="text-blue hover:text-blue-dark mr-4">Edit</Link>
                      <button onClick={() => deleteCategory(category.id)} className="text-red hover:text-red-dark">Delete</button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
