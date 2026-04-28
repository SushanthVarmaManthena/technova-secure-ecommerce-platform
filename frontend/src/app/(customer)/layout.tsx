"use client";

import { AuthProvider, useAuth } from "@/app/context/AuthContext";
import { ReduxProvider } from "@/redux/provider";
import { useAppSelector } from "@/redux/store";
import { selectCartCount } from "@/redux/features/cart-slice";
import { DashboardLayout, customerNavigationItems } from "@/components/Dashboard";
import { useEffect } from "react";
import { useRouter } from "next/navigation";

function CustomerLayoutContent({
    children,
}: {
    children: React.ReactNode;
}) {
    const { user, logout, loading } = useAuth();
    const router = useRouter();
    const cartCount = useAppSelector(selectCartCount);
    const wishlistItems = useAppSelector((state) => state.wishlistReducer.items);
    const wishlistCount = wishlistItems.length;

    // MFA middleware - redirect to setup if email verified but MFA not enabled
    useEffect(() => {
        if (!loading && user && user.is_verified && !user.mfa_enabled) {
            router.push("/setup-mfa?mandatory=true");
        }
    }, [user, loading, router]);

    // Handle logout
    const handleLogout = () => {
        logout();
    };

    // Create user object for dashboard
    const dashboardUser = user ? {
        id: user.id || '',
        email: user.email || '',
        name: user.name || user.email || '',
        avatar: user.image || undefined,
        role: 'customer' as const
    } : {
        id: '',
        email: '',
        name: '',
        role: 'customer' as const
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue mx-auto"></div>
                    <p className="text-gray-600 mt-4">Loading...</p>
                </div>
            </div>
        );
    }

    if (!user) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center">
                <div className="text-center">
                    <h1 className="text-2xl font-bold text-gray-900 mb-4">Access Denied</h1>
                    <p className="text-gray-600">Please log in to access your account dashboard.</p>
                </div>
            </div>
        );
    }

    return (
        <DashboardLayout
            type="customer"
            user={dashboardUser}
            navigationItems={customerNavigationItems}
            title="My Account"
            onLogout={handleLogout}
            cartCount={cartCount}
            wishlistCount={wishlistCount}
            notificationCount={0}
        >
            {children}
        </DashboardLayout>
    );
}

export default function CustomerLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <ReduxProvider>
            <AuthProvider>
                <CustomerLayoutContent>{children}</CustomerLayoutContent>
            </AuthProvider>
        </ReduxProvider>
    );
}
