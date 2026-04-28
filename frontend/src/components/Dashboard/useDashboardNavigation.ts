"use client";

import { useState, useEffect, useCallback } from 'react';
import { usePathname } from 'next/navigation';
import { UseDashboardNavigationReturn } from './types';
import { BREAKPOINTS, STORAGE_KEYS } from './config';
import { cacheManager, debounce, measureRenderTime } from './performance';

export const useDashboardNavigation = (): UseDashboardNavigationReturn => {
  // Responsive state
  const [isMobile, setIsMobile] = useState(false);
  const [isTablet, setIsTablet] = useState(false);
  
  // Sidebar state
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  
  // Active item tracking
  const [activeItem, setActiveItem] = useState('');
  
  const pathname = usePathname();

  // Initialize responsive state
  useEffect(() => {
    const measurePerformance = measureRenderTime('useDashboardNavigation');
    
    const updateScreenSize = debounce(() => {
      const width = window.innerWidth;
      setIsMobile(width < BREAKPOINTS.MOBILE);
      setIsTablet(width >= BREAKPOINTS.MOBILE && width < BREAKPOINTS.DESKTOP);
      
      // Auto-hide sidebar on mobile
      if (width < BREAKPOINTS.MOBILE) {
        setSidebarOpen(false);
      } else {
        // Restore sidebar state on desktop using cache
        const savedCollapsed = cacheManager.get<boolean>('sidebar-collapsed') ?? 
                              (localStorage.getItem(STORAGE_KEYS.SIDEBAR_COLLAPSED) ? 
                               JSON.parse(localStorage.getItem(STORAGE_KEYS.SIDEBAR_COLLAPSED)!) : false);
        setSidebarCollapsed(savedCollapsed);
      }
    }, 150); // Debounce resize events

    // Initial check
    updateScreenSize();

    // Listen for resize events
    window.addEventListener('resize', updateScreenSize);
    
    measurePerformance();
    
    return () => {
      window.removeEventListener('resize', updateScreenSize);
    };
  }, []);

  // Track active item based on pathname
  useEffect(() => {
    // Extract the active item from pathname
    const pathSegments = pathname.split('/').filter(Boolean);
    
    if (pathSegments.length === 0) {
      setActiveItem('dashboard');
    } else if (pathSegments[0] === 'admin') {
      // Admin routes
      if (pathSegments.length === 1 || pathSegments[1] === 'dashboard') {
        setActiveItem('dashboard');
      } else {
        setActiveItem(pathSegments[1]);
      }
    } else if (pathSegments[0] === 'dashboard') {
      // Customer routes
      if (pathSegments.length === 1) {
        setActiveItem('dashboard');
      } else {
        setActiveItem(pathSegments[1]);
      }
    } else {
      // Other routes
      setActiveItem(pathSegments[0]);
    }
  }, [pathname]);

  // Persist active item with caching
  useEffect(() => {
    if (activeItem) {
      cacheManager.set('last-active-item', activeItem);
      localStorage.setItem(STORAGE_KEYS.LAST_ACTIVE_ITEM, activeItem);
    }
  }, [activeItem]);

  // Toggle sidebar
  const toggleSidebar = useCallback(() => {
    if (isMobile) {
      setSidebarOpen(prev => !prev);
    } else {
      setSidebarCollapsed(prev => {
        const newCollapsed = !prev;
        cacheManager.set('sidebar-collapsed', newCollapsed);
        localStorage.setItem(STORAGE_KEYS.SIDEBAR_COLLAPSED, JSON.stringify(newCollapsed));
        return newCollapsed;
      });
    }
  }, [isMobile]);

  // Close sidebar
  const closeSidebar = useCallback(() => {
    setSidebarOpen(false);
  }, []);

  // Collapse sidebar (desktop only)
  const collapseSidebar = useCallback(() => {
    if (!isMobile) {
      setSidebarCollapsed(prev => {
        const newCollapsed = !prev;
        cacheManager.set('sidebar-collapsed', newCollapsed);
        localStorage.setItem(STORAGE_KEYS.SIDEBAR_COLLAPSED, JSON.stringify(newCollapsed));
        return newCollapsed;
      });
    }
  }, [isMobile]);

  // Set active item manually
  const setActiveItemManually = useCallback((id: string) => {
    setActiveItem(id);
  }, []);

  return {
    isMobile,
    isTablet,
    sidebarOpen,
    sidebarCollapsed,
    activeItem,
    toggleSidebar,
    closeSidebar,
    collapseSidebar,
    setActiveItem: setActiveItemManually
  };
};