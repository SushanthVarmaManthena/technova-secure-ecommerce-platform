"use client";

import React, { useState, useRef, useEffect } from 'react';
import { 
  Bars3Icon, 
  ShoppingCartIcon, 
  HeartIcon, 
  BellIcon,
  ChevronDownIcon,
  UserIcon,
  Cog6ToothIcon,
  ArrowRightStartOnRectangleIcon,
  ArrowTopRightOnSquareIcon,
  ArrowLeftIcon
} from '@heroicons/react/24/outline';
import Link from 'next/link';
import { DashboardLayoutProps } from './types';
import { DashboardSidebar } from './DashboardSidebar';
import { useDashboardNavigation } from './useDashboardNavigation';
import { dashboardConfig } from './config';

export const DashboardLayout: React.FC<DashboardLayoutProps> = ({
  type,
  children,
  title,
  user,
  navigationItems,
  onLogout,
  cartCount = 0,
  wishlistCount = 0,
  notificationCount = 0
}) => {
  const {
    isMobile,
    sidebarOpen,
    sidebarCollapsed,
    toggleSidebar,
    closeSidebar
  } = useDashboardNavigation();

  // User dropdown state
  const [userDropdownOpen, setUserDropdownOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Get branding based on dashboard type
  const branding = type === 'admin' ? dashboardConfig.admin.branding : dashboardConfig.customer.branding;

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setUserDropdownOpen(false);
      }
    };

    if (userDropdownOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [userDropdownOpen]);

  // Close dropdown on escape key
  useEffect(() => {
    const handleEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setUserDropdownOpen(false);
      }
    };

    if (userDropdownOpen) {
      document.addEventListener('keydown', handleEscape);
      return () => document.removeEventListener('keydown', handleEscape);
    }
  }, [userDropdownOpen]);

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <DashboardSidebar
        type={type}
        isOpen={sidebarOpen}
        isCollapsed={sidebarCollapsed}
        onClose={closeSidebar}
        onLogout={onLogout}
        user={user}
        navigationItems={navigationItems}
        className="dashboard-sidebar"
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-30">
          <div className="px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-between h-16">
              {/* Left side - Toggle button and title */}
              <div className="flex items-center space-x-4">
                {/* Sidebar toggle button */}
                <button
                  onClick={toggleSidebar}
                  className="p-2 rounded-lg text-gray-500 hover:text-gray-700 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-blue-500 min-h-[44px] min-w-[44px] transition-colors"
                  aria-label={isMobile ? 'Open sidebar' : (sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar')}
                  aria-expanded={isMobile ? sidebarOpen : !sidebarCollapsed}
                  aria-controls="dashboard-sidebar"
                >
                  <Bars3Icon className="w-6 h-6" />
                </button>

                {/* Title */}
                <div className="flex items-center">
                  <h1 className="text-xl font-semibold text-gray-900">
                    {title || branding.title}
                  </h1>
                </div>
              </div>

              {/* Right side - Navbar icons and user info */}
              <div className="flex items-center space-x-2">
                {/* Navbar Icons - Only for customer dashboard */}
                {type === 'customer' && (
                  <div className="flex items-center space-x-1 mr-4">
                    {/* Cart Icon with Counter */}
                    <Link
                      href="/cart"
                      className="relative p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                      aria-label={`Shopping cart (${cartCount} items)`}
                    >
                      <ShoppingCartIcon className="w-6 h-6" />
                      {cartCount > 0 && (
                        <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center font-medium">
                          {cartCount}
                        </span>
                      )}
                    </Link>

                    {/* Wishlist Icon with Counter */}
                    <Link
                      href="/wishlist"
                      className="relative p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                      aria-label={`Wishlist (${wishlistCount} items)`}
                    >
                      <HeartIcon className="w-6 h-6" />
                      {wishlistCount > 0 && (
                        <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center font-medium">
                          {wishlistCount}
                        </span>
                      )}
                    </Link>

                    {/* Notifications Icon with Counter */}
                    <Link
                      href="/dashboard/notifications"
                      className="relative p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                      aria-label={`Notifications (${notificationCount} unread)`}
                    >
                      <BellIcon className="w-6 h-6" />
                      {notificationCount > 0 && (
                        <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center font-medium">
                          {notificationCount}
                        </span>
                      )}
                    </Link>
                  </div>
                )}

                {/* User Dropdown */}
                <div className="relative" ref={dropdownRef}>
                  <button
                    onClick={() => setUserDropdownOpen(!userDropdownOpen)}
                    className="flex items-center space-x-2 pl-4 border-l border-gray-200 hover:bg-gray-50 rounded-lg p-2 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500"
                    aria-expanded={userDropdownOpen}
                    aria-haspopup="true"
                    aria-label="User menu"
                  >
                    {/* User Avatar */}
                    <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
                      {user.avatar ? (
                        <img 
                          src={user.avatar} 
                          alt={user.name || user.email}
                          className="w-8 h-8 rounded-full object-cover"
                        />
                      ) : (
                        <span className="text-sm font-medium text-white">
                          {(user.name || user.email).charAt(0).toUpperCase()}
                        </span>
                      )}
                    </div>

                    <ChevronDownIcon 
                      className={`w-4 h-4 text-gray-500 transition-transform ${userDropdownOpen ? 'rotate-180' : ''}`} 
                    />
                  </button>

                  {/* Dropdown Menu */}
                  {userDropdownOpen && (
                    <div className="absolute right-0 mt-2 w-64 bg-white rounded-lg shadow-lg border border-gray-200 py-2 z-50 max-w-[calc(100vw-2rem)] sm:max-w-none">
                      {/* User Info Header */}
                      <div className="px-4 py-3 border-b border-gray-100">
                        <div className="flex items-center space-x-3">
                          <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center flex-shrink-0">
                            {user.avatar ? (
                              <img 
                                src={user.avatar} 
                                alt={user.name || user.email}
                                className="w-10 h-10 rounded-full object-cover"
                              />
                            ) : (
                              <span className="text-sm font-medium text-white">
                                {(user.name || user.email).charAt(0).toUpperCase()}
                              </span>
                            )}
                          </div>
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-semibold text-gray-900 truncate">
                              {user.name || user.email}
                            </p>
                            <p className="text-xs text-gray-500 truncate">
                              {user.email}
                            </p>
                          </div>
                        </div>
                      </div>

                      {/* Menu Items */}
                      <div className="py-2">
                        {/* Profile Link */}
                        <Link
                          href={type === 'admin' ? '/admin/profile' : '/dashboard/profile'}
                          className="flex items-center px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
                          onClick={() => setUserDropdownOpen(false)}
                        >
                          <UserIcon className="w-4 h-4 mr-3 text-gray-500 flex-shrink-0" />
                          Profile
                        </Link>

                        {/* Settings Link */}
                        <Link
                          href={type === 'admin' ? '/admin/settings' : '/dashboard/settings'}
                          className="flex items-center px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
                          onClick={() => setUserDropdownOpen(false)}
                        >
                          <Cog6ToothIcon className="w-4 h-4 mr-3 text-gray-500 flex-shrink-0" />
                          Settings
                        </Link>

                        {/* Divider */}
                        <div className="my-2 border-t border-gray-100" />

                        {/* External Link */}
                        <a
                          href={type === 'admin' ? '/' : '/shop-with-sidebar'}
                          className="flex items-center px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={() => setUserDropdownOpen(false)}
                        >
                          {type === 'admin' ? (
                            <>
                              <ArrowTopRightOnSquareIcon className="w-4 h-4 mr-3 text-gray-500 flex-shrink-0" />
                              View Site
                            </>
                          ) : (
                            <>
                              <ArrowLeftIcon className="w-4 h-4 mr-3 text-gray-500 flex-shrink-0" />
                              Back to Shop
                            </>
                          )}
                        </a>

                        {/* Divider */}
                        <div className="my-2 border-t border-gray-100" />

                        {/* Logout */}
                        <button
                          onClick={() => {
                            setUserDropdownOpen(false);
                            onLogout?.();
                          }}
                          className="flex items-center w-full px-4 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors"
                        >
                          <ArrowRightStartOnRectangleIcon className="w-4 h-4 mr-3 text-red-500 flex-shrink-0" />
                          Logout
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main 
          className={`
            flex-1 transition-all duration-300 ease-in-out
            ${sidebarCollapsed && !isMobile ? 'ml-0' : ''}
          `}
        >
          <div className="py-8">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              {children}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
};