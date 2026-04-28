"use client";

import { useRouter, usePathname } from "next/navigation";
import { BottomTabBarProps, TabItem } from "./types";
import { navigationConfig } from "./config";

const Badge = ({ count, className = "" }: { count: number; className?: string }) => {
  if (count <= 0) return null;
  
  return (
    <span className={`absolute -top-1.5 -right-1.5 w-[18px] h-[18px] text-white bg-red-600 text-[10px] font-normal rounded-full inline-flex items-center justify-center ${className}`}>
      {count > 99 ? '99+' : count}
    </span>
  );
};

const TabItemComponent = ({ 
  tab, 
  isActive, 
  badgeCount = 0, 
  onClick 
}: { 
  tab: TabItem; 
  isActive: boolean; 
  badgeCount?: number; 
  onClick: () => void; 
}) => {
  const IconComponent = isActive ? tab.activeIcon : tab.icon;
  
  return (
    <button
      onClick={onClick}
      className={`flex flex-col items-center justify-center min-h-[44px] min-w-[44px] px-2 py-1 transition-colors duration-200 ${
        isActive ? 'text-blue-600' : 'text-gray-600 hover:text-gray-800'
      }`}
      aria-label={tab.label}
      role="tab"
      aria-selected={isActive}
    >
      <div className="relative">
        <IconComponent className="w-6 h-6" />
        {tab.badge && <Badge count={badgeCount} />}
      </div>
      <span className={`text-xs mt-1 font-medium ${isActive ? 'text-blue-600' : 'text-gray-600'}`}>
        {tab.label}
      </span>
    </button>
  );
};

const BottomTabBar = ({ 
  isVisible, 
  activeTab, 
  cartCount, 
  wishlistCount, 
  isAuthenticated, 
  onTabChange 
}: BottomTabBarProps) => {
  const router = useRouter();
  const pathname = usePathname();

  const getBadgeCount = (tab: TabItem): number => {
    if (!tab.badge) return 0;
    return tab.badge === 'cartCount' ? cartCount : wishlistCount;
  };

  const getActiveTabFromPath = (): string => {
    const currentTab = navigationConfig.bottomTabs.find(tab => {
      if (tab.path === '/' && pathname === '/') return true;
      if (tab.path !== '/' && pathname.startsWith(tab.path)) return true;
      return false;
    });
    return currentTab?.id || 'home';
  };

  const currentActiveTab = activeTab || getActiveTabFromPath();

  const handleTabClick = (tab: TabItem) => {
    if (tab.requiresAuth && !isAuthenticated) {
      router.push('/signin');
      return;
    }
    
    onTabChange(tab.id);
    router.push(tab.path);
  };

  if (!isVisible) return null;

  return (
    <nav 
      className="fixed bottom-0 left-0 right-0 z-40 bg-white border-t border-gray-200 md:hidden"
      role="tablist"
      aria-label="Bottom navigation"
    >
      <div className="flex items-center justify-around px-2 py-1 max-w-md mx-auto">
        {navigationConfig.bottomTabs.map((tab) => (
          <TabItemComponent
            key={tab.id}
            tab={tab}
            isActive={currentActiveTab === tab.id}
            badgeCount={getBadgeCount(tab)}
            onClick={() => handleTabClick(tab)}
          />
        ))}
      </div>
    </nav>
  );
};

export default BottomTabBar;