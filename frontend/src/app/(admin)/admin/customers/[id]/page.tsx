"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { adminCustomerService } from "@/services/adminCustomerService";

export default function AdminCustomerDetailsPage() {
  const { loading: authLoading, isAdmin } = useAuth();
  const params = useParams();
  const router = useRouter();
  const id = params?.id as string;

  const [customer, setCustomer] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!authLoading && !isAdmin) {
      router.push("/signin");
    }
  }, [authLoading, isAdmin, router]);

  useEffect(() => {
    if (isAdmin) {
      fetchCustomer();
    }
  }, [isAdmin, id]);

  const fetchCustomer = async () => {
    try {
      const data = await adminCustomerService.getCustomer(id);
      setCustomer(data);
    } catch (err) {
      console.error("Error fetching customer:", err);
      setError("Failed to load customer details.");
    } finally {
      setLoading(false);
    }
  };

  const toggleStatus = async () => {
    setUpdating(true);
    try {
      if (customer.is_active) {
        await adminCustomerService.deactivateCustomer(id);
      } else {
        await adminCustomerService.activateCustomer(id);
      }
      await fetchCustomer(); // Refresh
    } catch (err) {
      console.error("Error toggling status:", err);
      alert("Failed to update account status.");
    } finally {
      setUpdating(false);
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

  if (!customer) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <p className="text-red-500">{error || "Customer not found."}</p>
        <Link href="/admin/customers" className="text-blue mt-4 inline-block underline">Back to Customers</Link>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-dark mb-2">
            {customer.first_name || customer.last_name 
              ? `${customer.first_name} ${customer.last_name}` 
              : customer.email}
          </h1>
          <p className="text-dark-4">User ID: {customer.id}</p>
        </div>
        <Link
          href="/admin/customers"
          className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
        >
          ← Back to Customers
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          {/* Detailed Info */}
          <div className="bg-white rounded-xl border border-gray-3 p-6 shadow-sm">
            <h3 className="font-semibold text-dark mb-6 border-b border-gray-3 pb-2 text-lg">Account Details</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-y-6 gap-x-12">
              <div>
                <p className="text-sm text-dark-4 mb-1">Email Address</p>
                <p className="text-dark font-medium">{customer.email}</p>
              </div>
              <div>
                <p className="text-sm text-dark-4 mb-1">Phone Number</p>
                <p className="text-dark font-medium">{customer.phone_number || "Not provided"}</p>
              </div>
              <div>
                <p className="text-sm text-dark-4 mb-1">Date Joined</p>
                <p className="text-dark font-medium">{new Date(customer.date_joined).toLocaleDateString()}</p>
              </div>
              <div>
                <p className="text-sm text-dark-4 mb-1">Last Login</p>
                <p className="text-dark font-medium">
                  {customer.last_login ? new Date(customer.last_login).toLocaleString() : "Never"}
                </p>
              </div>
              <div>
                <p className="text-sm text-dark-4 mb-1">Current Role</p>
                <span className="px-3 py-1 bg-blue/10 text-blue text-xs font-semibold rounded-full">
                  {customer.is_superuser ? "Administrator" : customer.is_staff ? "Staff Member" : "Customer"}
                </span>
              </div>
              <div>
                <p className="text-sm text-dark-4 mb-1">Status</p>
                <span className={`px-3 py-1 text-xs font-semibold rounded-full ${customer.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                  {customer.is_active ? "Active" : "Disabled"}
                </span>
              </div>
            </div>
          </div>
        </div>

        <div className="space-y-8">
           {/* Actions */}
           <div className="bg-white rounded-xl border border-gray-3 p-6 shadow-sm">
              <h3 className="font-semibold text-dark mb-4">Account Actions</h3>
              <div className="space-y-4">
                 <button 
                   onClick={toggleStatus}
                   disabled={updating}
                   className={`w-full py-3 px-4 rounded-lg font-semibold transition-colors ${
                     customer.is_active 
                       ? 'bg-red-50 text-red-600 hover:bg-red-100' 
                       : 'bg-green-50 text-green-600 hover:bg-green-100'
                   }`}
                 >
                   {updating ? "Processing..." : (customer.is_active ? "Deactivate Account" : "Activate Account")}
                 </button>
                 
                 <button className="w-full py-3 px-4 bg-gray-100 text-dark rounded-lg hover:bg-gray-200 transition-colors">
                   Reset Password
                 </button>
                 
                 <p className="text-xs text-dark-4 text-center mt-4 italic">
                   Note: Deactivating an account will prevent the user from logging in but will not delete their history.
                 </p>
              </div>
           </div>
        </div>
      </div>
    </div>
  );
}
