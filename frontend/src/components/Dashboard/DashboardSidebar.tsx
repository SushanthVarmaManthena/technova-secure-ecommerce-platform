"use client";

import React, { useEffect, useState } from 'react';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { DashboardSidebarProps } from './types';
import { BREAKPOINTS, dashboardConfig } from './config';
import { NavigationItem } from './NavigationItem';
import { SidebarFooter } from './SidebarFooter';

export const DashboardSidebar: React.FC<DashboardSidebarProps> = ({
  type,
  isOpen,
  isCollapsed,
  onClose,
  onLogout,
  user,
  navigationItems,
  className = ''
}) => {
  // Get external links based on dashboard type
  const externalLinks = type === 'admin' ? dashboardConfig.admin.externalLinks : dashboardConfig.customer.externalLinks;
  
  // Check for reduced motion preference
  const [prefersReducedMotion, setPrefersReducedMotion] = useState(false);
  
  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
    setPrefersReducedMotion(mediaQuery.matches);
    
    const handleChange = (e: MediaQueryListEvent) => {
      setPrefersReducedMotion(e.matches);
    };
    
    mediaQuery.addEventListener('change', handleChange);
    return () => mediaQuery.removeEventListener('change', handleChange);
  }, []);

  // Prevent background scrolling when sidebar is open on mobile
  useEffect(() => {
    if (isOpen && window.innerWidth < BREAKPOINTS.MOBILE) {
      document.body.style.overflow = 'hidden';
      return () => {
        document.body.style.overflow = '';
      };
    }
  }, [isOpen]);

  // Handle escape key to close sidebar
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };

    if (isOpen) {
      document.addEventListener('keydown', handleEscape);
      return () => document.removeEventListener('keydown', handleEscape);
    }
  }, [isOpen, onClose]);
  
  // Handle logout
  const handleLogout = () => {
    if (onLogout) {
      onLogout();
    }
  };

  // Animation classes based on motion preference
  const getAnimationClasses = () => {
    if (prefersReducedMotion) {
      return '';
    }
    return 'transform transition-transform duration-300 ease-in-out';
  };
  // Responsive visibility logic with animations
  const sidebarClasses = `
    fixed inset-y-0 left-0 z-50 w-80 bg-white shadow-xl ${getAnimationClasses()}
    md:relative md:translate-x-0 md:shadow-lg md:border-r md:border-gray-200
    ${isOpen ? 'translate-x-0' : '-translate-x-full'}
    ${isCollapsed ? 'md:w-16' : 'md:w-80'}
    ${!prefersReducedMotion && isCollapsed ? 'md:transition-all md:duration-300 md:ease-out' : ''}
    ${className}
  `;

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-40 md:hidden"
          onClick={onClose}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              onClose();
            }
          }}
          role="button"
          tabIndex={0}
          aria-label="Close sidebar"
        />
      )}
      
      {/* Sidebar */}
      <aside 
        className={sidebarClasses}
        role="complementary"
        aria-label={`${type === 'admin' ? 'Admin' : 'Customer'} dashboard sidebar`}
        aria-hidden={!isOpen}
      >
        {/* Sidebar Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-100">
          <div className="flex items-center space-x-3">
            {/* User Avatar */}
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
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
            
            {/* User Info - Hidden when collapsed */}
            {!isCollapsed && (
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold text-gray-900 truncate">
                  {user.name || user.email}
                </p>
                <p className="text-xs text-gray-500 truncate">
                  {user.email}
                </p>
              </div>
            )}
          </div>
          
          {/* Close button for mobile */}
          <button
            onClick={onClose}
            className="md:hidden p-2 rounded-lg text-gray-400 hover:text-gray-600 hover:bg-gray-100 transition-colors"
            aria-label="Close sidebar"
          >
            <XMarkIcon className="w-5 h-5" />
          </button>
        </div>

        {/* Navigation */}
        <nav 
          className="flex-1 p-6 overflow-y-auto"
          role="navigation"
          aria-label={`${type === 'admin' ? 'Admin' : 'Customer'} dashboard navigation`}
        >
          <ul className="space-y-2" role="menu">
            {navigationItems.map((item) => (
              <li key={item.id} role="none">
                <NavigationItem 
                  item={item} 
                  isCollapsed={isCollapsed}
                  // Remove badge counters from sidebar
                />
                {/* Divider */}
                {item.divider && (
                  <div className="my-4 border-t border-gray-100" role="separator" />
                )}
              </li>
            ))}
          </ul>
        </nav>

        {/* Footer */}
        <SidebarFooter 
          externalLinks={externalLinks}
          isCollapsed={isCollapsed}
          onLogout={handleLogout}
        />
      </aside>
    </>
  );
};
