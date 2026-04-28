"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import Image from "next/image";
import Link from "next/link";
import { AuthenticatedSidebarProps, SidebarNavItem } from "./types";
import { CloseIcon } from "./icons";
import { useAuth } from "@/app/context/AuthContext";
import { useAppSelector } from "@/redux/store";

const UserProfile = ({ user }: { user: any }) => {
  const displayName = user.name || user.first_name || user.email?.split('@')[0] || 'User';
  const avatarSrc = user.image || '/images/default-avatar.svg';

  return (
    <div className="flex items-center p-4 border-b border-gray-200">
      <div className="relative w-12 h-12 mr-3">
        <Image
          src={avatarSrc}
          alt={displayName}
          fill
          className="rounded-full object-cover"
          onError={(e) => {
            const target = e.target as HTMLImageElement;
            target.src = '/images/default-avatar.svg';
          }}
        />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-gray-900 truncate">
          {displayName}
        </p>
        <p className="text-sm text-gray-500 truncate">
          {user.email}
        </p>
      </div>
    </div>
  );
};

const NavigationItem = ({ 
  item, 
  badgeCount = 0, 
  onClose 
}: { 
  item: SidebarNavItem; 
  badgeCount?: number; 
  onClose: () => void; 
}) => {
  const router = useRouter();
  const { logout } = useAuth();

  const handleClick = async (e: React.MouseEvent) => {
    e.preventDefault();
    
    if (item.id === 'logout') {
      await logout();
      onClose();
      return;
    }

    if (item.onClick) {
      item.onClick();
    } else if (item.path && item.path !== '#') {
      router.push(item.path);
    }
    
    onClose();
  };

  return (
    <>
      {item.divider && <hr className="my-2 border-gray-200" />}
      <Link
        href={item.path === '#' ? '#' : item.path}
        onClick={handleClick}
        className="flex items-center px-4 py-3 text-sm text-gray-700 hover:bg-gray-100 hover:text-gray-900 transition-colors duration-200"
        role="menuitem"
      >
        <item.icon className="w-5 h-5 mr-3 text-gray-400" />
        <span className="flex-1">{item.label}</span>
        {item.badge && badgeCount > 0 && (
          <span className="ml-2 px-2 py-1 text-xs bg-red-600 text-white rounded-full">
            {badgeCount > 99 ? '99+' : badgeCount}
          </span>
        )}
      </Link>
    </>
  );
};

const AuthenticatedSidebar = ({ 
  isOpen, 
  onClose, 
  user, 
  navigationItems 
}: AuthenticatedSidebarProps) => {
  // Check for reduced motion preference
  const prefersReducedMotion = typeof window !== 'undefined' 
    ? window.matchMedia('(prefers-reduced-motion: reduce)').matches 
    : false;

  // Get real-time counts from Redux store
  const cartCount = useAppSelector((state) => state.cartReducer).items?.length || 0;
  const wishlistCount = useAppSelector((state) => state.wishlistReducer).items?.length || 0;

  // Close sidebar on escape key
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };

    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [isOpen, onClose]);

  // Prevent body scroll when sidebar is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }

    return () => {
      document.body.style.overflow = '';
    };
  }, [isOpen]);

  const getBadgeCount = (item: SidebarNavItem): number => {
    // Connect to Redux store for real-time counts
    if (item.badge === 'cartCount') return cartCount;
    if (item.badge === 'wishlistCount') return wishlistCount;
    return 0;
  };

  return (
    <>
      {/* Backdrop */}
      <div
        className={`fixed inset-0 bg-black bg-opacity-50 z-50 transition-opacity ${
          prefersReducedMotion ? 'duration-0' : 'duration-300'
        } ${
          isOpen ? 'opacity-100' : 'opacity-0 pointer-events-none'
        }`}
        onClick={onClose}
        aria-hidden="true"
      />

      {/* Sidebar */}
      <div
        className={`fixed top-0 left-0 h-full w-80 max-w-[85vw] bg-white z-50 shadow-xl transform transition-transform ${
          prefersReducedMotion ? 'duration-0' : 'duration-300 ease-in-out'
        } ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
        role="dialog"
        aria-modal="true"
        aria-labelledby="sidebar-title"
      >
        <div className="flex flex-col h-full">
          {/* Header */}
          <div className="flex items-center justify-between p-4 border-b border-gray-200">
            <h2 id="sidebar-title" className="text-lg font-semibold text-gray-900">
              Navigation
            </h2>
            <button
              onClick={onClose}
              className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors duration-200"
              aria-label="Close sidebar"
            >
              <CloseIcon className="w-5 h-5" />
            </button>
          </div>

          {/* User Profile */}
          <UserProfile user={user} />

          {/* Navigation Items */}
          <nav className="flex-1 py-2 overflow-y-auto" role="menu">
            {navigationItems.map((item) => (
              <NavigationItem
                key={item.id}
                item={item}
                badgeCount={getBadgeCount(item)}
                onClose={onClose}
              />
            ))}
          </nav>
        </div>
      </div>
    </>
  );
};

export default AuthenticatedSidebar;