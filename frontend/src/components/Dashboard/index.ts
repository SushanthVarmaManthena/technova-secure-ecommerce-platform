// Types
export type {
  User,
  ExternalLink,
  DashboardSidebarProps,
  DashboardLayoutProps,
  UseDashboardNavigationReturn,
  DashboardConfig,
  DashboardNavigationState,
  SidebarAnimations
} from './types';

// Configuration
export {
  adminNavigationItems,
  adminExternalLinks,
  customerNavigationItems,
  customerExternalLinks,
  dashboardConfig,
  sidebarAnimations,
  BREAKPOINTS,
  STORAGE_KEYS
} from './config';

// Components
export { DashboardSidebar } from './DashboardSidebar';
export { DashboardLayout } from './DashboardLayout';
export { NavigationItem } from './NavigationItem';
export { SidebarFooter } from './SidebarFooter';

// Hooks
export { useDashboardNavigation } from './useDashboardNavigation';

// Performance utilities
export { cacheManager, measureRenderTime, debounce } from './performance';
