"use client";

import React from 'react';
import { ArrowRightStartOnRectangleIcon } from '@heroicons/react/24/outline';
import { ExternalLink } from './types';
import { NavigationItem } from './NavigationItem';

interface SidebarFooterProps {
  externalLinks: ExternalLink[];
  isCollapsed?: boolean;
  onLogout: () => void;
}

export const SidebarFooter: React.FC<SidebarFooterProps> = ({
  externalLinks,
  isCollapsed = false,
  onLogout
}) => {
  const logoutClasses = `
    flex items-center w-full px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200
    text-gray-600 hover:text-red-600 hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-red-500
    min-h-[44px] min-w-[44px]
    ${isCollapsed ? 'justify-center' : 'justify-start'}
  `;

  return (
    <div className="border-t border-gray-100 p-6 space-y-2">
      {/* External Links */}
      {externalLinks.map((link) => (
        <NavigationItem
          key={link.id}
          item={{
            id: link.id,
            label: link.label,
            href: link.href,
            icon: link.icon,
            external: link.external
          }}
          isCollapsed={isCollapsed}
        />
      ))}
      
      {/* Logout Button */}
      <button
        onClick={onLogout}
        className={logoutClasses}
        title={isCollapsed ? 'Logout' : undefined}
        aria-label="Logout"
        role="menuitem"
      >
        <ArrowRightStartOnRectangleIcon 
          className={`w-5 h-5 ${isCollapsed ? '' : 'mr-3'} text-gray-500`} 
        />
        {!isCollapsed && <span>Logout</span>}
      </button>
    </div>
  );
};