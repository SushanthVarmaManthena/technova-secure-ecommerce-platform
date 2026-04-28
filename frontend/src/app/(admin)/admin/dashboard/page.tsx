"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { adminDashboardService, DashboardStats, RecentOrder } from "@/services/adminDashboardService";
import { formatPrice } from "@/utils/formatPrice";

interface DashboardStat {
    label: string;
    value: string | number;
    icon: string;
    href: string;
    color: string;
}

export default function AdminDashboardPage() {
    const { user, loading: authLoading, isAdmin } = useAuth();
    const [stats, setStats] = useState<DashboardStat[]>([]);
    const [recentOrders, setRecentOrders] = useState<RecentOrder[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!authLoading && !isAdmin) {
            // Redirect if not an admin
            window.location.href = "/signin";
        }
    }, [authLoading, isAdmin]);

    useEffect(() => {
        if (isAdmin) {
            fetchDashboardData();
        }
    }, [isAdmin]);

    const fetchDashboardData = async () => {
        try {
            // Fetch actual dashboard data from API
            const [dashboardStats, orders] = await Promise.all([
                adminDashboardService.getStats(),
                adminDashboardService.getRecentOrders(5)
            ]);

            setStats([
                { label: "Total Products", value: dashboardStats.totalProducts, icon: "📦", href: "/admin/products", color: "bg-blue" },
                { label: "Total Orders", value: dashboardStats.totalOrders, icon: "🛒", href: "/admin/orders", color: "bg-green" },
                { label: "Total Customers", value: dashboardStats.totalCustomers, icon: "👥", href: "/admin/customers", color: "bg-purple" },
                { label: "Total Revenue", value: formatPrice(dashboardStats.totalRevenue), icon: "💰", href: "/admin/reports", color: "bg-orange" },
            ]);

            setRecentOrders(orders);
        } catch (error) {
            console.error("Error fetching dashboard data:", error);
        } finally {
            setLoading(false);
        }
    };

    const getStatusColor = (status: string) => {
        switch (status.toLowerCase()) {
            case "processing":
                return "bg-yellow-100 text-yellow-800";
            case "shipped":
                return "bg-blue-100 text-blue-800";
            case "delivered":
                return "bg-green-100 text-green-800";
            case "cancelled":
                return "bg-red-100 text-red-800";
            default:
                return "bg-gray-100 text-gray-800";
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
            {/* Welcome Section */}
            <div className="bg-gradient-to-r from-dark to-dark-light rounded-xl p-8 mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">
                    Admin Dashboard
                </h1>
                <p className="text-white/80">
                    Welcome back, {user?.first_name || user?.email || 'Admin'}! Manage your store from here.
                </p>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                {stats.map((stat, index) => (
                    <Link href={stat.href} key={index}>
                        <div className="bg-white rounded-xl border border-gray-3 p-6 hover:shadow-lg transition-shadow cursor-pointer">
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-dark-4 text-sm mb-1">{stat.label}</p>
                                    <p className="text-3xl font-bold text-dark">{stat.value}</p>
                                </div>
                                <span className={`${stat.color} w-12 h-12 rounded-full flex items-center justify-center text-2xl`}>
                                    {stat.icon}
                                </span>
                            </div>
                        </div>
                    </Link>
                ))}
            </div>

            {/* Quick Actions */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
                <Link href="/admin/products/new">
                    <div className="bg-white rounded-xl border border-gray-3 p-4 text-center hover:border-blue hover:text-blue transition-colors cursor-pointer">
                        <span className="text-2xl block mb-2">➕</span>
                        <span className="text-dark font-medium">Add Product</span>
                    </div>
                </Link>
                <Link href="/admin/orders">
                    <div className="bg-white rounded-xl border border-gray-3 p-4 text-center hover:border-blue hover:text-blue transition-colors cursor-pointer">
                        <span className="text-2xl block mb-2">📦</span>
                        <span className="text-dark font-medium">Manage Orders</span>
                    </div>
                </Link>
                <Link href="/admin/customers">
                    <div className="bg-white rounded-xl border border-gray-3 p-4 text-center hover:border-blue hover:text-blue transition-colors cursor-pointer">
                        <span className="text-2xl block mb-2">👤</span>
                        <span className="text-dark font-medium">Manage Users</span>
                    </div>
                </Link>
                <Link href="/admin/media">
                    <div className="bg-white rounded-xl border border-gray-3 p-4 text-center hover:border-blue hover:text-blue transition-colors cursor-pointer">
                        <span className="text-2xl block mb-2">🖼️</span>
                        <span className="text-dark font-medium">Media Library</span>
                    </div>
                </Link>
            </div>

            {/* Recent Orders Table */}
            <div className="bg-white rounded-xl border border-gray-3 overflow-hidden">
                <div className="p-6 border-b border-gray-3">
                    <div className="flex items-center justify-between">
                        <h2 className="text-xl font-bold text-dark">Recent Orders</h2>
                        <Link href="/admin/orders" className="text-blue hover:text-blue-dark text-sm font-medium">
                            View All →
                        </Link>
                    </div>
                </div>
                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead className="bg-gray-50">
                            <tr>
                                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">
                                    Order ID
                                </th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">
                                    Customer
                                </th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">
                                    Total
                                </th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">
                                    Status
                                </th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-dark-4 uppercase tracking-wider">
                                    Date
                                </th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-3">
                            {recentOrders.map((order) => (
                                <tr key={order.id} className="hover:bg-gray-50">
                                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-dark">
                                        #{order.id}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-dark">
                                        {order.customer}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-dark font-medium">
                                        {formatPrice(order.total)}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(order.status)}`}>
                                            {order.status}
                                        </span>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-dark-4">
                                        {order.date}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}
