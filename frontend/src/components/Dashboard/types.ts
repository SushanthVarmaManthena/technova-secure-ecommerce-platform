import { ReactNode } from 'react';

// User interface for dashboard navigation
export interface User {
  id: string;
  email: string;
  name?: string;
  avatar?: string;
  role: 'admin' | 'customer';
}

// Navigation item configuration
export interface NavigationItem {
  id: string;
  label: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
  badge?: number | string;
  isActive?: boolean;
  divider?: boolean;
  external?: boolean;
}

// External link configuration
export interface ExternalLink {
  id: string;
  label: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
  external: boolean;
}

// Dashboard sidebar props
export interface DashboardSidebarProps {
  type: 'admin' | 'customer';
  isOpen: boolean;
  isCollapsed: boolean;
  onClose: () => void;
  onLogout?: () => void;
  user: User;
  navigationItems: NavigationItem[];
  className?: string;
}

// Dashboard layout props
export interface DashboardLayoutProps {
  type: 'admin' | 'customer';
  children: ReactNode;
  title?: string;
  user: User;
  navigationItems: NavigationItem[];
  onLogout?: () => void;
  cartCount?: number;
  wishlistCount?: number;
  notificationCount?: number;
}

// Navigation hook return type
export interface UseDashboardNavigationReturn {
  isMobile: boolean;
  isTablet: boolean;
  sidebarOpen: boolean;
  sidebarCollapsed: boolean;
  activeItem: string;
  toggleSidebar: () => void;
  closeSidebar: () => void;
  collapseSidebar: () => void;
  setActiveItem: (id: string) => void;
}

// Dashboard configuration
export interface DashboardConfig {
  admin: {
    navigationItems: NavigationItem[];
    branding: {
      title: string;
      logo?: string;
    };
    externalLinks: ExternalLink[];
  };
  customer: {
    navigationItems: NavigationItem[];
    branding: {
      title: string;
      logo?: string;
    };
    externalLinks: ExternalLink[];
  };
  responsive: {
    breakpoints: {
      mobile: number;
      tablet: number;
      desktop: number;
    };
    sidebarWidth: {
      expanded: number;
      collapsed: number;
    };
  };
}

// Navigation state
export interface DashboardNavigationState {
  sidebarOpen: boolean;
  sidebarCollapsed: boolean;
  activeItem: string;
  isMobile: boolean;
  isTablet: boolean;
  preferences: {
    sidebarCollapsed: boolean;
    lastActiveItem: string;
  };
}

// Sidebar animation configuration
export interface SidebarAnimations {
  mobile: {
    enter: string;
    enterFrom: string;
    enterTo: string;
    leave: string;
    leaveFrom: string;
    leaveTo: string;
  };
  desktop: {
    expand: string;
    collapse: string;
  };
}