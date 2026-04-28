import { 
  HomeIcon, 
  ShoppingBagIcon, 
  ShoppingCartIcon, 
  HeartIcon, 
  UserIcon,
  Cog6ToothIcon,
  ChartBarIcon,
  ArchiveBoxIcon,
  FolderIcon,
  UsersIcon,
  PencilIcon,
  PhotoIcon,
  ArrowLeftIcon,
  ArrowTopRightOnSquareIcon,
  MapPinIcon,
  BellIcon,
  StarIcon
} from '@heroicons/react/24/outline';

import {
  HomeIcon as HomeIconSolid,
  ShoppingBagIcon as ShoppingBagIconSolid,
  ShoppingCartIcon as ShoppingCartIconSolid,
  HeartIcon as HeartIconSolid,
  UserIcon as UserIconSolid,
  Cog6ToothIcon as Cog6ToothIconSolid,
  ChartBarIcon as ChartBarIconSolid,
  ArchiveBoxIcon as ArchiveBoxIconSolid,
  FolderIcon as FolderIconSolid,
  UsersIcon as UsersIconSolid,
  PencilIcon as PencilIconSolid,
  PhotoIcon as PhotoIconSolid
} from '@heroicons/react/24/solid';

import { NavigationItem, ExternalLink, DashboardConfig, SidebarAnimations } from './types';

// Admin dashboard navigation items
export const adminNavigationItems: NavigationItem[] = [
  {
    id: 'dashboard',
    label: 'Dashboard',
    href: '/admin/dashboard',
    icon: ChartBarIcon
  },
  {
    id: 'products',
    label: 'Products',
    href: '/admin/products',
    icon: ArchiveBoxIcon
  },
  {
    id: 'categories',
    label: 'Categories',
    href: '/admin/categories',
    icon: FolderIcon
  },
  {
    id: 'orders',
    label: 'Orders',
    href: '/admin/orders',
    icon: ShoppingCartIcon
  },
  {
    id: 'customers',
    label: 'Customers',
    href: '/admin/customers',
    icon: UsersIcon
  },
  {
    id: 'blog',
    label: 'Blog',
    href: '/admin/blog',
    icon: PencilIcon
  },
  {
    id: 'media',
    label: 'Media',
    href: '/admin/media',
    icon: PhotoIcon
  },
  {
    id: 'settings',
    label: 'Settings',
    href: '/admin/settings',
    icon: Cog6ToothIcon,
    divider: true
  }
];

// Admin external links
export const adminExternalLinks: ExternalLink[] = [
  {
    id: 'view-site',
    label: 'View Site',
    href: '/',
    icon: ArrowTopRightOnSquareIcon,
    external: true
  }
];

// Customer dashboard navigation items
export const customerNavigationItems: NavigationItem[] = [
  {
    id: 'dashboard',
    label: 'Dashboard',
    href: '/dashboard',
    icon: HomeIcon
  },
  {
    id: 'orders',
    label: 'My Orders',
    href: '/dashboard/orders',
    icon: ArchiveBoxIcon
  },
  {
    id: 'addresses',
    label: 'Addresses',
    href: '/dashboard/addresses',
    icon: MapPinIcon
  },
  {
    id: 'profile',
    label: 'Profile',
    href: '/dashboard/profile',
    icon: UserIcon
  },
  {
    id: 'notifications',
    label: 'Notifications',
    href: '/dashboard/notifications',
    icon: BellIcon
  },
  {
    id: 'reviews',
    label: 'My Reviews',
    href: '/dashboard/reviews',
    icon: StarIcon
  },
  {
    id: 'settings',
    label: 'Settings',
    href: '/dashboard/settings',
    icon: Cog6ToothIcon,
    divider: true
  }
];

// Customer external links
export const customerExternalLinks: ExternalLink[] = [
  {
    id: 'back-to-shop',
    label: 'Back to Shop',
    href: '/shop-with-sidebar',
    icon: ArrowLeftIcon,
    external: true
  }
];

// Dashboard configuration
export const dashboardConfig: DashboardConfig = {
  admin: {
    navigationItems: adminNavigationItems,
    branding: {
      title: 'TechNova Admin',
      logo: undefined
    },
    externalLinks: adminExternalLinks
  },
  customer: {
    navigationItems: customerNavigationItems,
    branding: {
      title: 'My Account',
      logo: undefined
    },
    externalLinks: customerExternalLinks
  },
  responsive: {
    breakpoints: {
      mobile: 768,
      tablet: 1024,
      desktop: 1280
    },
    sidebarWidth: {
      expanded: 280,
      collapsed: 64
    }
  }
};

// Sidebar animations configuration
export const sidebarAnimations: SidebarAnimations = {
  mobile: {
    enter: 'transform transition-transform duration-300 ease-out',
    enterFrom: '-translate-x-full',
    enterTo: 'translate-x-0',
    leave: 'transform transition-transform duration-300 ease-in',
    leaveFrom: 'translate-x-0',
    leaveTo: '-translate-x-full'
  },
  desktop: {
    expand: 'width transition-all duration-300 ease-out',
    collapse: 'width transition-all duration-300 ease-out'
  }
};

// Responsive breakpoints
export const BREAKPOINTS = {
  MOBILE: 768,
  TABLET: 1024,
  DESKTOP: 1280
} as const;

// Storage keys
export const STORAGE_KEYS = {
  SIDEBAR_COLLAPSED: 'dashboard-sidebar-collapsed',
  SIDEBAR_OPEN: 'dashboard-sidebar-open',
  LAST_ACTIVE_ITEM: 'dashboard-last-active-item'
} as const;