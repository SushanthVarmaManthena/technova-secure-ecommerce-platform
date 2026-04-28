"use client";

import { useAuth } from "@/app/context/AuthContext";
import { useAppSelector } from "@/redux/store";
import BottomTabBar from "./BottomTabBar";
import useResponsiveNavigation from "./useResponsiveNavigation";

const NavigationWrapper = () => {
  const { user } = useAuth();
  const { 
    isMobile, 
    showBottomTabs, 
    activeTab, 
    setActiveTab 
  } = useResponsiveNavigation();
  
  const cartCount = useAppSelector((state) => state.cartReducer).items?.length || 0;
  const wishlistCount = useAppSelector((state) => state.wishlistReducer).items?.length || 0;

  return (
    <BottomTabBar
      isVisible={showBottomTabs}
      activeTab={activeTab}
      cartCount={cartCount}
      wishlistCount={wishlistCount}
      isAuthenticated={!!user}
      onTabChange={setActiveTab}
    />
  );
};

export default NavigationWrapper;