"use client";

import React, { useState, useEffect } from "react";
import { FormField } from "./AdminForm";
import { adminCategoryService } from "@/services/adminCategoryService";

interface CategoryFormProps {
  initialData?: any;
  onSubmit: (data: any) => void;
  loading?: boolean;
}

export const CategoryForm: React.FC<CategoryFormProps> = ({ initialData, onSubmit, loading }) => {
  const [formData, setFormData] = useState({
    name: "",
    slug: "",
    description: "",
    parent: "",
    is_featured: false,
    is_active: true
  });

  const [categories, setCategories] = useState<any[]>([]);

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const data = await adminCategoryService.getCategories();
        // Filter out current category to prevent circular parent-child relationship
        const filtered = initialData 
          ? data.filter((c: any) => c.id !== initialData.id)
          : data;
        setCategories(filtered);
      } catch (error) {
        console.error("Error fetching categories:", error);
      }
    };
    fetchCategories();
  }, [initialData]);

  useEffect(() => {
    if (initialData) {
      setFormData({
        name: initialData.name || "",
        slug: initialData.slug || "",
        description: initialData.description || "",
        parent: initialData.parent?.id || initialData.parent || "",
        is_featured: !!initialData.is_featured,
        is_active: !!initialData.is_active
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

    // Auto-generate slug from name if it's a new category
    if (name === "name" && !initialData) {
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
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-4">
          <FormField
            label="Category Name"
            name="name"
            value={formData.name}
            onChange={handleChange}
            required
            placeholder="e.g. Electronics"
          />
          <FormField
            label="Slug"
            name="slug"
            value={formData.slug}
            onChange={handleChange}
            required
            placeholder="e.g. electronics"
          />
        </div>
        <div className="space-y-4">
          <FormField
            label="Parent Category"
            name="parent"
            type="select"
            value={formData.parent}
            onChange={handleChange}
            options={categories.map(c => ({ value: c.id, label: c.name }))}
          />
          <div className="flex gap-6 pt-4">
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
        </div>
      </div>

      <FormField
        label="Description"
        name="description"
        type="textarea"
        value={formData.description}
        onChange={handleChange}
        rows={4}
      />
      
      <div className="pt-6 flex justify-end">
        <button
          onClick={handleSubmit}
          disabled={loading}
          className="px-8 py-3 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50 font-semibold"
        >
          {loading ? "Saving..." : "Save Category"}
        </button>
      </div>
    </div>
  );
};
