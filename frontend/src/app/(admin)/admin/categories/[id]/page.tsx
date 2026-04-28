"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { adminCategoryService } from "@/services/adminCategoryService";
import { CategoryForm } from "@/components/Admin/CategoryForm";

export default function AdminEditCategoryPage() {
  const { loading: authLoading, isAdmin } = useAuth();
  const params = useParams();
  const router = useRouter();
  const id = params?.id as string;
  const isNew = id === "new";

  const [category, setCategory] = useState<any>(null);
  const [loading, setLoading] = useState(!isNew);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!authLoading && !isAdmin) {
      router.push("/signin");
    }
  }, [authLoading, isAdmin, router]);

  useEffect(() => {
    if (isAdmin && !isNew) {
      fetchCategory();
    }
  }, [isAdmin, isNew, id]);

  const fetchCategory = async () => {
    try {
      const data = await adminCategoryService.getCategory(id);
      setCategory(data);
    } catch (err) {
      console.error("Error fetching category:", err);
      setError("Failed to load category details.");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (formData: any) => {
    setSaving(true);
    setError("");
    try {
      if (isNew) {
        await adminCategoryService.createCategory(formData);
      } else {
        await adminCategoryService.updateCategory(id, formData);
      }
      router.push("/admin/categories");
    } catch (err: any) {
      console.error("Error saving category:", err);
      setError(err.response?.data?.message || "Failed to save category. Please check your data.");
    } finally {
      setSaving(false);
    }
  };

  if (authLoading || loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-dark mb-2">
            {isNew ? "Create Category" : "Edit Category"}
          </h1>
          <p className="text-dark-4">Manage category hierarchy and display settings</p>
        </div>
        <Link
          href="/admin/categories"
          className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
        >
          ← Back to Categories
        </Link>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-100 text-red-800 rounded-lg">
          {error}
        </div>
      )}

      <div className="bg-white rounded-xl border border-gray-3 p-8 shadow-sm">
        <CategoryForm 
          initialData={category} 
          onSubmit={handleSubmit} 
          loading={saving} 
        />
      </div>
    </div>
  );
}
