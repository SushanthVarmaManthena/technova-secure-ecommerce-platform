import { NavigationConfig } from "./types";
import {
  HomeIcon,
  HomeIconFilled,
  ShopIcon,
  ShopIconFilled,
  CartIcon,
  CartIconFilled,
  HeartIcon,
  HeartIconFilled,
  UserIcon,
  UserIconFilled,
  DashboardIcon,
  OrdersIcon,
  SettingsIcon,
  LogoutIcon,
} from "./icons";

export const navigationConfig: NavigationConfig = {
  bottomTabs: [
    {
      id: 'home',
      label: 'Home',
      icon: HomeIcon,
      activeIcon: HomeIconFilled,
      path: '/'
    },
    {
      id: 'shop',
      label: 'Shop',
      icon: ShopIcon,
      activeIcon: ShopIconFilled,
      path: '/shop-with-sidebar'
    },
    {
      id: 'cart',
      label: 'Cart',
      icon: CartIcon,
      activeIcon: CartIconFilled,
      path: '/cart',
      badge: 'cartCount'
    },
    {
      id: 'wishlist',
      label: 'Wishlist',
      icon: HeartIcon,
      activeIcon: HeartIconFilled,
      path: '/wishlist',
      badge: 'wishlistCount'
    },
    {
      id: 'profile',
      label: 'Profile',
      icon: UserIcon,
      activeIcon: UserIconFilled,
      path: '/account',
      requiresAuth: true
    }
  ],
  sidebarItems: {
    authenticated: [
      {
        id: 'dashboard',
        label: 'Dashboard',
        icon: DashboardIcon,
        path: '/dashboard'
      },
      {
        id: 'orders',
        label: 'My Orders',
        icon: OrdersIcon,
        path: '/orders'
      },
      {
        id: 'account',
        label: 'Account Settings',
        icon: SettingsIcon,
        path: '/account'
      },
      {
        id: 'wishlist',
        label: 'Wishlist',
        icon: HeartIcon,
        path: '/wishlist',
        badge: 'wishlistCount'
      },
      {
        id: 'logout',
        label: 'Logout',
        icon: LogoutIcon,
        path: '#',
        divider: true
      }
    ],
    admin: [
      {
        id: 'admin-dashboard',
        label: 'Admin Dashboard',
        icon: DashboardIcon,
        path: '/admin/dashboard'
      },
      {
        id: 'dashboard',
        label: 'User Dashboard',
        icon: DashboardIcon,
        path: '/dashboard'
      },
      {
        id: 'orders',
        label: 'My Orders',
        icon: OrdersIcon,
        path: '/orders'
      },
      {
        id: 'account',
        label: 'Account Settings',
        icon: SettingsIcon,
        path: '/account'
      },
      {
        id: 'wishlist',
        label: 'Wishlist',
        icon: HeartIcon,
        path: '/wishlist',
        badge: 'wishlistCount'
      },
      {
        id: 'logout',
        label: 'Logout',
        icon: LogoutIcon,
        path: '#',
        divider: true
      }
    ]
  },
  breakpoints: {
    mobile: 768,
    tablet: 1024,
    desktop: 1280
  }
};