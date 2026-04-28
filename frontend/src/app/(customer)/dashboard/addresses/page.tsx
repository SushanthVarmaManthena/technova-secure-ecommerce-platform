"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import apiClient from "@/lib/api-client";

interface Address {
  id: string;
  label: string;
  first_name: string;
  last_name: string;
  address_line1: string;
  address_line2?: string;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  phone: string;
  is_default: boolean;
}

const emptyForm = (): Omit<Address, "id" | "is_default"> => ({
  label: "Home",
  first_name: "",
  last_name: "",
  address_line1: "",
  address_line2: "",
  city: "",
  state: "",
  postal_code: "",
  country: "United States",
  phone: "",
});

export default function AddressesPage() {
  const { loading: authLoading, isCustomer } = useAuth();
  const [addresses, setAddresses] = useState<Address[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingAddress, setEditingAddress] = useState<Address | null>(null);
  const [formData, setFormData] = useState(emptyForm());
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!authLoading && !isCustomer) {
      window.location.href = "/signin";
    }
  }, [authLoading, isCustomer]);

  useEffect(() => {
    if (isCustomer) fetchAddresses();
  }, [isCustomer]);

  const fetchAddresses = async () => {
    try {
      const res = await apiClient.get("/accounts/addresses/");
      setAddresses(res.data.results ?? res.data);
    } catch (err) {
      console.error("Error fetching addresses:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this address?")) return;
    try {
      await apiClient.delete(`/accounts/addresses/${id}/`);
      setAddresses((prev) => prev.filter((a) => a.id !== id));
    } catch (err) {
      console.error("Error deleting address:", err);
    }
  };

  const handleSetDefault = async (id: string) => {
    try {
      const res = await apiClient.post(`/accounts/addresses/${id}/set-default/`);
      setAddresses((prev) =>
        prev.map((a) => ({ ...a, is_default: a.id === id ? res.data.is_default : false }))
      );
    } catch (err) {
      console.error("Error setting default address:", err);
    }
  };

  const openEdit = (address: Address) => {
    setEditingAddress(address);
    setFormData({
      label: address.label,
      first_name: address.first_name,
      last_name: address.last_name,
      address_line1: address.address_line1,
      address_line2: address.address_line2 ?? "",
      city: address.city,
      state: address.state,
      postal_code: address.postal_code,
      country: address.country,
      phone: address.phone,
    });
    setShowForm(true);
  };

  const openNew = () => {
    setEditingAddress(null);
    setFormData(emptyForm());
    setShowForm(true);
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      if (editingAddress) {
        const res = await apiClient.patch(`/accounts/addresses/${editingAddress.id}/`, formData);
        setAddresses((prev) => prev.map((a) => (a.id === editingAddress.id ? res.data : a)));
      } else {
        const res = await apiClient.post("/accounts/addresses/", formData);
        setAddresses((prev) => [...prev, res.data]);
      }
      setShowForm(false);
      setEditingAddress(null);
    } catch (err: any) {
      setError(err?.response?.data?.detail ?? "Failed to save address.");
    } finally {
      setSaving(false);
    }
  };

  if (authLoading || loading) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="flex items-center justify-center min-h-[400px]">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="pb-20">
      <div className="container">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-dark mb-2">My Addresses</h1>
            <p className="text-dark-4">Manage your shipping and billing addresses</p>
          </div>
          <Link
            href="/dashboard"
            className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
          >
            ← Back to Dashboard
          </Link>
        </div>

        {!showForm && (
          <button
            onClick={openNew}
            className="w-full mb-6 py-4 border-2 border-dashed border-gray-3 rounded-xl text-dark-4 hover:border-blue hover:text-blue transition-colors"
          >
            + Add New Address
          </button>
        )}

        {showForm && (
          <div className="bg-white rounded-xl border border-gray-3 p-6 mb-6">
            <h3 className="text-xl font-semibold text-dark mb-4">
              {editingAddress ? "Edit Address" : "Add New Address"}
            </h3>
            {error && <p className="mb-4 text-red text-sm">{error}</p>}
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Label</label>
                <input
                  type="text"
                  name="label"
                  value={formData.label}
                  onChange={handleChange}
                  placeholder="Home, Work, etc."
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">First Name</label>
                  <input type="text" name="first_name" value={formData.first_name} onChange={handleChange} required className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">Last Name</label>
                  <input type="text" name="last_name" value={formData.last_name} onChange={handleChange} required className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Address Line 1</label>
                <input type="text" name="address_line1" value={formData.address_line1} onChange={handleChange} required className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
              </div>
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Address Line 2 (Optional)</label>
                <input type="text" name="address_line2" value={formData.address_line2} onChange={handleChange} className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">City</label>
                  <input type="text" name="city" value={formData.city} onChange={handleChange} required className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">State/Province</label>
                  <input type="text" name="state" value={formData.state} onChange={handleChange} required className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">Postal Code</label>
                  <input type="text" name="postal_code" value={formData.postal_code} onChange={handleChange} required className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">Country</label>
                  <input type="text" name="country" value={formData.country} onChange={handleChange} required className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Phone Number</label>
                <input type="tel" name="phone" value={formData.phone} onChange={handleChange} className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
              </div>
              <div className="flex gap-4 pt-4">
                <button type="submit" disabled={saving} className="px-6 py-2 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50">
                  {saving ? "Saving..." : "Save Address"}
                </button>
                <button type="button" onClick={() => { setShowForm(false); setEditingAddress(null); }} className="px-6 py-2 border border-gray-3 text-dark rounded-lg hover:border-gray-4 transition-colors">
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {addresses.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {addresses.map((address) => (
              <div key={address.id} className="bg-white rounded-xl border border-gray-3 p-6 relative">
                {address.is_default && (
                  <span className="absolute top-4 right-4 px-2 py-1 bg-blue text-white text-xs rounded">Default</span>
                )}
                <h3 className="font-semibold text-dark mb-2">{address.label || "Address"}</h3>
                <p className="text-dark-4">
                  {address.first_name} {address.last_name}<br />
                  {address.address_line1}<br />
                  {address.address_line2 && <>{address.address_line2}<br /></>}
                  {address.city}, {address.state} {address.postal_code}<br />
                  {address.country}<br />
                  {address.phone}
                </p>
                <div className="flex gap-4 mt-4 pt-4 border-t border-gray-3">
                  <button onClick={() => openEdit(address)} className="text-blue hover:text-blue-dark text-sm font-medium">Edit</button>
                  {!address.is_default && (
                    <button onClick={() => handleSetDefault(address.id)} className="text-dark-4 hover:text-dark text-sm font-medium">Set as Default</button>
                  )}
                  <button onClick={() => handleDelete(address.id)} className="text-red hover:text-red-dark text-sm font-medium">Delete</button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          !showForm && (
            <div className="text-center py-16 bg-white rounded-xl border border-gray-3">
              <span className="text-6xl block mb-4">📍</span>
              <h3 className="text-xl font-semibold text-dark mb-2">No addresses saved</h3>
              <p className="text-dark-4 mb-6">Add an address to speed up checkout.</p>
              <button onClick={openNew} className="inline-block px-6 py-3 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors">
                Add Address
              </button>
            </div>
          )
        )}
      </div>
    </section>
  );
}
