"use client";

import { useState, useEffect, useCallback } from "react";
import { usePathname } from "next/navigation";
import { UseResponsiveNavigationReturn } from "./types";
import { navigationConfig } from "./config";

const useResponsiveNavigation = (): UseResponsiveNavigationReturn => {
  const [isMobile, setIsMobile] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [activeTab, setActiveTab] = useState('home');
  const pathname = usePathname();

  // Screen size detection
  useEffect(() => {
    const checkScreenSize = () => {
      setIsMobile(window.innerWidth < navigationConfig.breakpoints.mobile);
    };

    // Initial check
    checkScreenSize();

    // Add resize listener with debounce
    let timeoutId: NodeJS.Timeout;
    const debouncedResize = () => {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(checkScreenSize, 150);
    };

    window.addEventListener('resize', debouncedResize);
    return () => {
      window.removeEventListener('resize', debouncedResize);
      clearTimeout(timeoutId);
    };
  }, []);

  // Auto-close sidebar on desktop
  useEffect(() => {
    if (!isMobile && sidebarOpen) {
      setSidebarOpen(false);
    }
  }, [isMobile, sidebarOpen]);

  // Update active tab based on current path
  useEffect(() => {
    const currentTab = navigationConfig.bottomTabs.find(tab => {
      if (tab.path === '/' && pathname === '/') return true;
      if (tab.path !== '/' && pathname.startsWith(tab.path)) return true;
      return false;
    });
    
    if (currentTab) {
      setActiveTab(currentTab.id);
    }
  }, [pathname]);

  // Persist active tab in session storage
  useEffect(() => {
    if (typeof window !== 'undefined') {
      sessionStorage.setItem('activeTab', activeTab);
    }
  }, [activeTab]);

  // Restore active tab from session storage
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const savedTab = sessionStorage.getItem('activeTab');
      if (savedTab) {
        setActiveTab(savedTab);
      }
    }
  }, []);

  const toggleSidebar = useCallback(() => {
    setSidebarOpen(prev => !prev);
  }, []);

  const handleSetActiveTab = useCallback((tab: string) => {
    setActiveTab(tab);
  }, []);

  return {
    isMobile,
    showBottomTabs: isMobile,
    showSidebar: sidebarOpen,
    activeTab,
    sidebarOpen,
    toggleSidebar,
    setActiveTab: handleSetActiveTab,
  };
};

export default useResponsiveNavigation;