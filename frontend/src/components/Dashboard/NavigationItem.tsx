"use client";

import React, { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { NavigationItem as NavigationItemType } from './types';

interface NavigationItemProps {
  item: NavigationItemType;
  isCollapsed?: boolean;
  badge?: number | string;
}

export const NavigationItem: React.FC<NavigationItemProps> = ({
  item,
  isCollapsed = false,
  badge
}) => {
  const pathname = usePathname();
  const isActive = pathname === item.href || pathname.startsWith(item.href + '/');
  const [showTooltip, setShowTooltip] = useState(false);
  
  const IconComponent = item.icon;
  
  const itemClasses = `
    relative flex items-center px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200
    min-h-[44px] min-w-[44px] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
    ${isActive 
      ? 'bg-blue-50 text-blue-700 shadow-sm' 
      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
    }
    ${isCollapsed ? 'justify-center' : 'justify-start'}
  `;

  const content = (
    <>
      {/* Icon */}
      <IconComponent 
        className={`w-5 h-5 ${isCollapsed ? '' : 'mr-3'} ${isActive ? 'text-blue-600' : 'text-gray-500'}`} 
      />
      
      {/* Label - Hidden when collapsed */}
      {!isCollapsed && (
        <span className="flex-1">{item.label}</span>
      )}
      
      {/* Badge - Hidden when collapsed */}
      {!isCollapsed && badge && (
        <span className="ml-2 inline-flex items-center justify-center px-2 py-1 text-xs font-bold leading-none text-white bg-red-600 rounded-full">
          {badge}
        </span>
      )}

      {/* Tooltip for collapsed state */}
      {isCollapsed && showTooltip && (
        <div className="absolute left-full ml-2 px-2 py-1 bg-gray-900 text-white text-xs rounded whitespace-nowrap z-50">
          {item.label}
          {badge && (
            <span className="ml-1 inline-flex items-center justify-center px-1 py-0.5 text-xs font-bold leading-none text-white bg-red-600 rounded-full">
              {badge}
            </span>
          )}
          <div className="absolute top-1/2 left-0 transform -translate-y-1/2 -translate-x-1 w-2 h-2 bg-gray-900 rotate-45"></div>
        </div>
      )}
    </>
  );

  const handleMouseEnter = () => {
    if (isCollapsed) {
      setShowTooltip(true);
    }
  };

  const handleMouseLeave = () => {
    if (isCollapsed) {
      setShowTooltip(false);
    }
  };

  if (item.external) {
    return (
      <a
        href={item.href}
        target="_blank"
        rel="noopener noreferrer"
        className={itemClasses}
        title={isCollapsed ? item.label : undefined}
        onMouseEnter={handleMouseEnter}
        onMouseLeave={handleMouseLeave}
        aria-label={`${item.label}${badge ? ` (${badge} items)` : ''} - Opens in new tab`}
        role="menuitem"
      >
        {content}
      </a>
    );
  }

  return (
    <Link
      href={item.href}
      className={itemClasses}
      title={isCollapsed ? item.label : undefined}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      aria-label={`${item.label}${badge ? ` (${badge} items)` : ''}${isActive ? ' - Current page' : ''}`}
      aria-current={isActive ? 'page' : undefined}
      role="menuitem"
    >
      {content}
    </Link>
  );
};