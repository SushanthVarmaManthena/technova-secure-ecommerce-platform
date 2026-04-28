"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { adminProductService } from "@/services/adminProductService";
import { ProductForm } from "@/components/Admin/ProductForm";

export default function AdminEditProductPage() {
  const { loading: authLoading, isAdmin } = useAuth();
  const params = useParams();
  const router = useRouter();
  const id = params?.id as string;
  const isNew = id === "new";

  const [product, setProduct] = useState<any>(null);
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
      fetchProduct();
    }
  }, [isAdmin, isNew, id]);

  const fetchProduct = async () => {
    try {
      const data = await adminProductService.getProduct(id);
      setProduct(data);
    } catch (err) {
      console.error("Error fetching product:", err);
      setError("Failed to load product details.");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (formData: any) => {
    setSaving(true);
    setError("");
    try {
      if (isNew) {
        await adminProductService.createProduct(formData);
      } else {
        await adminProductService.updateProduct(id, formData);
      }
      router.push("/admin/products");
    } catch (err: any) {
      console.error("Error saving product:", err);
      setError(err.response?.data?.message || "Failed to save product. Please check your data.");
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
            {isNew ? "Create Product" : "Edit Product"}
          </h1>
          <p className="text-dark-4">Manage product details, pricing, and settings</p>
        </div>
        <Link
          href="/admin/products"
          className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
        >
          ← Back to Products
        </Link>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-100 text-red-800 rounded-lg">
          {error}
        </div>
      )}

      <div className="bg-white rounded-xl border border-gray-3 p-8 shadow-sm">
        <ProductForm 
          initialData={product} 
          onSubmit={handleSubmit} 
          loading={saving} 
        />
      </div>
    </div>
  );
}
