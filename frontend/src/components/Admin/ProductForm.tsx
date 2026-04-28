"use client";

import React, { useState, useEffect } from "react";
import { FormField } from "./AdminForm";
import { adminCategoryService } from "@/services/adminCategoryService";

interface ProductFormProps {
  initialData?: any;
  onSubmit: (data: any) => void;
  loading?: boolean;
}

export const ProductForm: React.FC<ProductFormProps> = ({ initialData, onSubmit, loading }) => {
  const [formData, setFormData] = useState({
    title: "",
    slug: "",
    sku: "",
    description: "",
    short_description: "",
    price: "",
    discounted_price: "",
    stock_quantity: 0,
    category: "",
    is_featured: false,
    is_new_arrival: true,
    is_best_seller: false,
    is_active: true,
    meta_title: "",
    meta_description: ""
  });

  const [categories, setCategories] = useState<any[]>([]);

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const data = await adminCategoryService.getCategories();
        setCategories(data);
      } catch (error) {
        console.error("Error fetching categories:", error);
      }
    };
    fetchCategories();
  }, []);

  useEffect(() => {
    if (initialData) {
      setFormData({
        ...initialData,
        category: initialData.category?.id || initialData.category || ""
      });
    }
  }, [initialData]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    const val = type === "checkbox" ? (e.target as HTMLInputElement).checked : value;
    
    setFormData((prev) => ({
      ...prev,
      [name]: val
    }));

    // Auto-generate slug from title if it's a new product
    if (name === "title" && !initialData) {
      setFormData((prev) => ({
        ...prev,
        slug: value.toLowerCase().replace(/ /g, "-").replace(/[^\w-]+/g, "")
      }));
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-dark mb-4">Basic Information</h3>
          <FormField
            label="Product Title"
            name="title"
            value={formData.title}
            onChange={handleChange}
            required
            placeholder="e.g. Wireless Headphones"
          />
          <FormField
            label="Slug"
            name="slug"
            value={formData.slug}
            onChange={handleChange}
            required
            placeholder="e.g. wireless-headphones"
          />
          <FormField
            label="SKU"
            name="sku"
            value={formData.sku}
            onChange={handleChange}
            placeholder="e.g. WH-001"
          />
          <FormField
            label="Category"
            name="category"
            type="select"
            value={formData.category}
            onChange={handleChange}
            required
            options={categories.map(c => ({ value: c.id, label: c.name }))}
          />
        </div>

        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-dark mb-4">Pricing & Inventory</h3>
          <div className="grid grid-cols-2 gap-4">
            <FormField
              label="Price ($)"
              name="price"
              type="number"
              value={formData.price}
              onChange={handleChange}
              required
              placeholder="0.00"
            />
            <FormField
              label="Discount Price ($)"
              name="discounted_price"
              type="number"
              value={formData.discounted_price}
              onChange={handleChange}
              placeholder="0.00"
            />
          </div>
          <FormField
            label="Stock Quantity"
            name="stock_quantity"
            type="number"
            value={formData.stock_quantity}
            onChange={handleChange}
            required
          />
          <div className="grid grid-cols-2 gap-4 pt-4">
            <FormField
              label="Featured"
              name="is_featured"
              type="checkbox"
              value={formData.is_featured}
              onChange={handleChange}
            />
            <FormField
              label="Active"
              name="is_active"
              type="checkbox"
              value={formData.is_active}
              onChange={handleChange}
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <FormField
              label="New Arrival"
              name="is_new_arrival"
              type="checkbox"
              value={formData.is_new_arrival}
              onChange={handleChange}
            />
            <FormField
              label="Best Seller"
              name="is_best_seller"
              type="checkbox"
              value={formData.is_best_seller}
              onChange={handleChange}
            />
          </div>
        </div>
      </div>

      <div className="space-y-4">
        <h3 className="text-lg font-semibold text-dark mb-4">Descriptions</h3>
        <FormField
          label="Short Description"
          name="short_description"
          type="textarea"
          value={formData.short_description}
          onChange={handleChange}
          rows={2}
        />
        <FormField
          label="Full Description"
          name="description"
          type="textarea"
          value={formData.description}
          onChange={handleChange}
          rows={5}
        />
      </div>

      <div className="space-y-4 border-t border-gray-3 pt-6">
        <h3 className="text-lg font-semibold text-dark mb-4">SEO Metadata</h3>
        <FormField
          label="Meta Title"
          name="meta_title"
          value={formData.meta_title}
          onChange={handleChange}
        />
        <FormField
          label="Meta Description"
          name="meta_description"
          type="textarea"
          value={formData.meta_description}
          onChange={handleChange}
          rows={3}
        />
      </div>
      
      <div className="pt-6 flex justify-end">
        <button
          onClick={handleSubmit}
          disabled={loading}
          className="px-8 py-3 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50 font-semibold"
        >
          {loading ? "Saving..." : "Save Product"}
        </button>
      </div>
    </div>
  );
};
