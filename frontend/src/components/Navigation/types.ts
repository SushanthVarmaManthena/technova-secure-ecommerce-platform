import { User } from "@/app/context/AuthContext";

// Tab Item Configuration
export interface TabItem {
  id: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  activeIcon: React.ComponentType<{ className?: string }>;
  path: string;
  badge?: 'cartCount' | 'wishlistCount';
  requiresAuth?: boolean;
}

// Sidebar Navigation Item
export interface SidebarNavItem {
  id: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  path: string;
  badge?: 'cartCount' | 'wishlistCount';
  divider?: boolean;
  onClick?: () => void;
}

// Bottom Tab Bar Props
export interface BottomTabBarProps {
  isVisible: boolean;
  activeTab: string;
  cartCount: number;
  wishlistCount: number;
  isAuthenticated: boolean;
  onTabChange: (tab: string) => void;
}

// Authenticated Sidebar Props
export interface AuthenticatedSidebarProps {
  isOpen: boolean;
  onClose: () => void;
  user: User;
  navigationItems: SidebarNavItem[];
}

// Navigation Configuration
export interface NavigationConfig {
  bottomTabs: TabItem[];
  sidebarItems: {
    authenticated: SidebarNavItem[];
    admin: SidebarNavItem[];
  };
  breakpoints: {
    mobile: number;
    tablet: number;
    desktop: number;
  };
}

// Navigation State
export interface NavigationState {
  activeTab: string;
  sidebarOpen: boolean;
  isMobile: boolean;
  isAuthenticated: boolean;
  isAdmin: boolean;
  cartCount: number;
  wishlistCount: number;
}

// Responsive Navigation Hook Return Type
export interface UseResponsiveNavigationReturn {
  isMobile: boolean;
  showBottomTabs: boolean;
  showSidebar: boolean;
  activeTab: string;
  sidebarOpen: boolean;
  toggleSidebar: () => void;
  setActiveTab: (tab: string) => void;
}

// Badge Props
export interface BadgeProps {
  count: number;
  className?: string;
}

// Tab Item Props
export interface TabItemProps {
  tab: TabItem;
  isActive: boolean;
  badgeCount?: number;
  onClick: () => void;
}