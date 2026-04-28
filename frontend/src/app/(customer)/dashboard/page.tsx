"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import { useAppSelector } from "@/redux/store";
import { selectCartDetails, selectCartCount } from "@/redux/features/cart-slice";
import { orderService } from "@/services/orderService";
import { formatPrice } from "@/utils/formatPrice";
import Image from "next/image";

interface DashboardStat {
    label: string;
    value: string | number;
    icon: string;
    href: string;
}

export default function CustomerDashboardPage() {
    const { user, loading: authLoading, isCustomer } = useAuth();
    const [ordersCount, setOrdersCount] = useState(0);
    const [loading, setLoading] = useState(true);

    const cartDetails = useAppSelector(selectCartDetails);
    const cartCount = useAppSelector(selectCartCount);
    const wishlistItems = useAppSelector((state) => state.wishlistReducer.items);

    useEffect(() => {
        if (!authLoading && !isCustomer) {
            window.location.href = "/signin";
        }
    }, [authLoading, isCustomer]);

    useEffect(() => {
        if (isCustomer) {
            fetchOrders();
        }
    }, [isCustomer]);

    const fetchOrders = async () => {
        try {
            const ordersData = await orderService.getOrders();
            setOrdersCount(ordersData.length || 0);
        } catch (error) {
            console.error("Error fetching orders:", error);
        } finally {
            setLoading(false);
        }
    };

    const cartItems = Object.values(cartDetails || {});

    const stats: DashboardStat[] = [
        {
            label: "Cart Items",
            value: cartCount,
            icon: "🛒",
            href: "/cart"
        },
        {
            label: "Wishlist Items",
            value: wishlistItems.length,
            icon: "❤️",
            href: "/wishlist"
        },
        {
            label: "Orders",
            value: ordersCount,
            icon: "📦",
            href: "/dashboard/orders"
        }
    ];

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

    const cartTotal = cartItems.reduce((total, item) => total + item.price * item.quantity, 0);

    return (
        <section className="pb-20">
            <div className="container">
                {/* Welcome Section */}
                <div className="bg-gradient-to-r from-blue to-blue-dark rounded-xl p-8 mb-8">
                    <h1 className="text-3xl font-bold text-white mb-2">
                        Welcome back, {user?.first_name || user?.email || 'Customer'}!
                    </h1>
                    <p className="text-white/80">
                        Manage your account, track orders, and more from your personal dashboard.
                    </p>
                </div>

                {/* Stats Grid */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    {stats.map((stat, index) => (
                        <Link href={stat.href} key={index}>
                            <div className="bg-white rounded-xl border border-gray-3 p-6 hover:shadow-lg transition-shadow cursor-pointer">
                                <div className="flex items-center justify-between">
                                    <div>
                                        <p className="text-dark-4 text-sm mb-1">{stat.label}</p>
                                        <p className="text-3xl font-bold text-dark">{stat.value}</p>
                                    </div>
                                    <span className="text-4xl">{stat.icon}</span>
                                </div>
                            </div>
                        </Link>
                    ))}
                </div>

                {/* Quick Actions */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                    {/* Cart Summary */}
                    <div className="bg-white rounded-xl border border-gray-3 p-6">
                        <div className="flex items-center justify-between mb-4">
                            <h2 className="text-xl font-bold text-dark">Shopping Cart</h2>
                            <Link href="/cart" className="text-blue hover:text-blue-dark text-sm font-medium">
                                View All →
                            </Link>
                        </div>
                        {cartItems.length > 0 ? (
                            <>
                                <div className="space-y-3 mb-4">
                                    {cartItems.slice(0, 3).map((item: any) => (
                                        <div key={item.id} className="flex items-center gap-3">
                                            <div className="w-12 h-12 relative bg-[#F6F7FB] rounded-lg overflow-hidden">
                                                <Image
                                                    src={item.product_image || "/images/products/placeholder.jpg"}
                                                    alt={item.product_title}
                                                    fill
                                                    className="object-cover"
                                                />
                                            </div>
                                            <div className="flex-1">
                                                <p className="text-dark text-sm font-medium truncate">{item.product_title}</p>
                                                <p className="text-dark-4 text-xs">
                                                    {item.quantity} × {formatPrice(item.price)}
                                                </p>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                                <div className="border-t border-gray-3 pt-3 flex justify-between font-semibold">
                                    <span>Subtotal</span>
                                    <span>{formatPrice(cartTotal)}</span>
                                </div>
                            </>
                        ) : (
                            <p className="text-dark-4 text-center py-4">Your cart is empty</p>
                        )}
                        <Link
                            href="/cart"
                            className="block w-full py-3 mt-4 bg-blue text-white text-center font-medium rounded-lg hover:bg-blue-dark transition-colors"
                        >
                            Go to Cart
                        </Link>
                    </div>

                    {/* Wishlist Summary */}
                    <div className="bg-white rounded-xl border border-gray-3 p-6">
                        <div className="flex items-center justify-between mb-4">
                            <h2 className="text-xl font-bold text-dark">My Wishlist</h2>
                            <Link href="/wishlist" className="text-blue hover:text-blue-dark text-sm font-medium">
                                View All →
                            </Link>
                        </div>
                        {wishlistItems.length > 0 ? (
                            <div className="space-y-3">
                                {wishlistItems.slice(0, 3).map((item: any) => (
                                    <div key={item.id} className="flex items-center gap-3">
                                        <div className="w-12 h-12 relative bg-[#F6F7FB] rounded-lg overflow-hidden">
                                            <Image
                                                src={item.product_image || "/images/products/placeholder.jpg"}
                                                alt={item.product_title}
                                                fill
                                                className="object-cover"
                                            />
                                        </div>
                                        <div className="flex-1">
                                            <p className="text-dark text-sm font-medium truncate">{item.product_title}</p>
                                            <p className="text-blue font-medium">{formatPrice(item.price)}</p>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <p className="text-dark-4 text-center py-4">Your wishlist is empty</p>
                        )}
                        <Link
                            href="/wishlist"
                            className="block w-full py-3 mt-4 border border-gray-3 text-dark text-center font-medium rounded-lg hover:border-blue hover:text-blue transition-colors"
                        >
                            Go to Wishlist
                        </Link>
                    </div>
                </div>

                {/* Account Links */}
                <div className="bg-white rounded-xl border border-gray-3 p-6">
                    <h2 className="text-xl font-bold text-dark mb-4">Account Settings</h2>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        <Link
                            href="/dashboard/profile"
                            className="p-4 border border-gray-3 rounded-lg text-center hover:border-blue hover:text-blue transition-colors"
                        >
                            <span className="text-2xl block mb-2">👤</span>
                            <span className="text-dark font-medium">Profile</span>
                        </Link>
                        <Link
                            href="/dashboard/orders"
                            className="p-4 border border-gray-3 rounded-lg text-center hover:border-blue hover:text-blue transition-colors"
                        >
                            <span className="text-2xl block mb-2">📦</span>
                            <span className="text-dark font-medium">Orders</span>
                        </Link>
                        <Link
                            href="/dashboard/addresses"
                            className="p-4 border border-gray-3 rounded-lg text-center hover:border-blue hover:text-blue transition-colors"
                        >
                            <span className="text-2xl block mb-2">📍</span>
                            <span className="text-dark font-medium">Addresses</span>
                        </Link>
                        <Link
                            href="/dashboard/settings"
                            className="p-4 border border-gray-3 rounded-lg text-center hover:border-blue hover:text-blue transition-colors"
                        >
                            <span className="text-2xl block mb-2">⚙️</span>
                            <span className="text-dark font-medium">Settings</span>
                        </Link>
                    </div>
                </div>
            </div>
        </section>
    );
}
