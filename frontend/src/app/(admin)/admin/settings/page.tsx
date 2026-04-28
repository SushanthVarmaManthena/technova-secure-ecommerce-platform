"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";

export default function AdminSettingsPage() {
  const { loading: authLoading, isAdmin } = useAuth();
  const [loading, setLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState("");

  const [storeSettings, setStoreSettings] = useState({
    storeName: "TechNova Storefront",
    contactEmail: "support@technova.com",
    currency: "USD",
    taxRate: "8.5"
  });

  useEffect(() => {
    if (!authLoading && !isAdmin) {
      window.location.href = "/signin";
    }
  }, [authLoading, isAdmin]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setStoreSettings({ ...storeSettings, [e.target.name]: e.target.value });
  };

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    // Simulate API call
    setTimeout(() => {
      setLoading(false);
      setSuccessMessage("Settings saved successfully!");
      setTimeout(() => setSuccessMessage(""), 3000);
    }, 1000);
  };

  if (authLoading) {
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
          <h1 className="text-3xl font-bold text-dark mb-2">Store Settings</h1>
          <p className="text-dark-4">Configure your store preferences</p>
        </div>
        <Link
          href="/admin/dashboard"
          className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
        >
          ← Back
        </Link>
      </div>

      <div className="bg-white rounded-xl border border-gray-3 p-6 max-w-3xl">
        {successMessage && (
          <div className="mb-6 p-4 bg-green-100 text-green-800 rounded-lg">
            {successMessage}
          </div>
        )}

        <form onSubmit={handleSave} className="space-y-6">
          <div className="space-y-4">
            <h2 className="text-xl font-semibold text-dark border-b border-gray-3 pb-2">General</h2>
            
            <div>
              <label className="block text-sm font-medium text-dark mb-1">Store Name</label>
              <input
                type="text"
                name="storeName"
                value={storeSettings.storeName}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-dark mb-1">Contact Email</label>
              <input
                type="email"
                name="contactEmail"
                value={storeSettings.contactEmail}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
              />
            </div>
          </div>

          <div className="space-y-4 pt-4">
            <h2 className="text-xl font-semibold text-dark border-b border-gray-3 pb-2">Business & Taxes</h2>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Currency</label>
                <select
                  name="currency"
                  value={storeSettings.currency}
                  onChange={handleChange}
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                >
                  <option value="USD">USD ($)</option>
                  <option value="EUR">EUR (€)</option>
                  <option value="GBP">GBP (£)</option>
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Tax Rate (%)</label>
                <input
                  type="number"
                  step="0.1"
                  name="taxRate"
                  value={storeSettings.taxRate}
                  onChange={handleChange}
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>
            </div>
          </div>

          <div className="pt-6 flex justify-end">
            <button
              type="submit"
              disabled={loading}
              className="px-6 py-2 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
            >
              {loading ? "Saving..." : "Save Settings"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
