"use client";

export const dynamic = 'force-dynamic';

import { AuthProvider, useAuth } from "@/app/context/AuthContext";
import { ReduxProvider } from "@/redux/provider";
import { DashboardLayout, adminNavigationItems } from "@/components/Dashboard";
import CartProvider from "@/components/Providers/CartProvider";
import CartHydration from "@/components/Providers/CartHydration";
import WishlistHydration from "@/components/Providers/WishlistHydration";
import { useEffect } from "react";
import { useRouter } from "next/navigation";

function AdminLayoutContent({
    children,
}: {
    children: React.ReactNode;
}) {
    const { user, logout, loading } = useAuth();
    const router = useRouter();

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
        role: 'admin' as const
    } : {
        id: '',
        email: '',
        name: '',
        role: 'admin' as const
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-100 flex items-center justify-center">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue mx-auto"></div>
                    <p className="text-gray-600 mt-4">Loading...</p>
                </div>
            </div>
        );
    }

    if (!user) {
        return (
            <div className="min-h-screen bg-gray-100 flex items-center justify-center">
                <div className="text-center">
                    <h1 className="text-2xl font-bold text-gray-900 mb-4">Access Denied</h1>
                    <p className="text-gray-600">Please log in to access the admin dashboard.</p>
                </div>
            </div>
        );
    }

    return (
        <DashboardLayout
            type="admin"
            user={dashboardUser}
            navigationItems={adminNavigationItems}
            title="TechNova Admin"
            onLogout={handleLogout}
        >
            {children}
        </DashboardLayout>
    );
}

export default function AdminLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <ReduxProvider>
            <AuthProvider>
                <CartProvider>
                    <CartHydration />
                    <WishlistHydration />
                    <AdminLayoutContent>{children}</AdminLayoutContent>
                </CartProvider>
            </AuthProvider>
        </ReduxProvider>
    );
}
