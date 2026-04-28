import React from 'react';

// Performance optimization utilities for dashboard navigation

// Preload critical navigation icons
export const preloadNavigationIcons = () => {
  // This would typically preload icon fonts or SVG sprites
  // For Heroicons, they're already bundled with the component
  console.log('Navigation icons preloaded');
};

// Lazy load non-critical components
export const lazyLoadComponent = <T extends React.ComponentType<any>>(
  importFunc: () => Promise<{ default: T }>
) => {
  return React.lazy(importFunc);
};

// Performance monitoring
export const measureRenderTime = (componentName: string) => {
  const startTime = performance.now();
  
  return () => {
    const endTime = performance.now();
    const renderTime = endTime - startTime;
    
    if (renderTime > 100) {
      console.warn(`${componentName} render time: ${renderTime.toFixed(2)}ms (exceeds 100ms threshold)`);
    } else {
      console.log(`${componentName} render time: ${renderTime.toFixed(2)}ms`);
    }
  };
};

// Cache navigation preferences
const CACHE_PREFIX = 'dashboard-nav-';
const CACHE_EXPIRY = 24 * 60 * 60 * 1000; // 24 hours

interface CacheItem<T> {
  value: T;
  timestamp: number;
}

export const cacheManager = {
  set<T>(key: string, value: T): void {
    const item: CacheItem<T> = {
      value,
      timestamp: Date.now()
    };
    
    try {
      localStorage.setItem(CACHE_PREFIX + key, JSON.stringify(item));
    } catch (error) {
      console.warn('Failed to cache navigation preference:', error);
    }
  },

  get<T>(key: string): T | null {
    try {
      const cached = localStorage.getItem(CACHE_PREFIX + key);
      if (!cached) return null;

      const item: CacheItem<T> = JSON.parse(cached);
      
      // Check if cache is expired
      if (Date.now() - item.timestamp > CACHE_EXPIRY) {
        this.remove(key);
        return null;
      }

      return item.value;
    } catch (error) {
      console.warn('Failed to retrieve cached navigation preference:', error);
      return null;
    }
  },

  remove(key: string): void {
    try {
      localStorage.removeItem(CACHE_PREFIX + key);
    } catch (error) {
      console.warn('Failed to remove cached navigation preference:', error);
    }
  },

  clear(): void {
    try {
      Object.keys(localStorage)
        .filter(key => key.startsWith(CACHE_PREFIX))
        .forEach(key => localStorage.removeItem(key));
    } catch (error) {
      console.warn('Failed to clear navigation cache:', error);
    }
  }
};

// Debounce utility for resize events
export const debounce = <T extends (...args: any[]) => any>(
  func: T,
  wait: number
): ((...args: Parameters<T>) => void) => {
  let timeout: NodeJS.Timeout;
  
  return (...args: Parameters<T>) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), wait);
  };
};