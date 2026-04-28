"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { adminCustomerService } from "@/services/adminCustomerService";

export default function AdminCustomersPage() {
  const { loading: authLoading, isAdmin } = useAuth();
  const [customers, setCustomers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading && !isAdmin) {
      window.location.href = "/signin";
    }
  }, [authLoading, isAdmin]);

  useEffect(() => {
    if (isAdmin) {
      fetchCustomers();
    }
  }, [isAdmin]);

  const fetchCustomers = async () => {
    try {
      const data = await adminCustomerService.getCustomers();
      setCustomers(data);
    } catch (error) {
      console.error("Error fetching admin customers:", error);
    } finally {
      setLoading(false);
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
          <h1 className="text-3xl font-bold text-dark mb-2">Customers Management</h1>
          <p className="text-dark-4">View and manage registered users</p>
        </div>
        <Link
          href="/admin/dashboard"
          className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
        >
          ← Back
        </Link>
      </div>

      <div className="bg-white rounded-xl border border-gray-3 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-3">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">User</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Role</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">Joined</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-dark-4 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-3">
              {customers.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-6 py-12 text-center text-dark-4">
                    No customers found.
                  </td>
                </tr>
              ) : (
                customers.map((customer) => (
                  <tr key={customer.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        <div className="flex-shrink-0 h-10 w-10 relative bg-gray-200 rounded-full flex items-center justify-center text-lg text-dark">
                          {customer.first_name ? customer.first_name.charAt(0) : customer.email.charAt(0).toUpperCase()}
                        </div>
                        <div className="ml-4">
                          <div className="text-sm font-medium text-dark">
                            {customer.first_name || customer.last_name ? `${customer.first_name} ${customer.last_name}`.trim() : "No Name"}
                          </div>
                          <div className="text-sm text-dark-4">{customer.email}</div>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="px-2 py-1 text-xs font-medium rounded-full bg-blue/10 text-blue">
                        {customer.is_superuser ? "Admin" : customer.is_staff ? "Staff" : "Customer"}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${customer.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                        {customer.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-dark-4">
                        {new Date(customer.date_joined).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <Link href={`/admin/customers/${customer.id}`} className="text-blue hover:text-blue-dark">View Profile</Link>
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
