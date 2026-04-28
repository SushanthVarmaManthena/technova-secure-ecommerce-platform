"use client";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useDispatch } from "react-redux";
import { useCart } from "@/hooks/useCart";
import { menuData } from "./menuData";
import MobileMenu from "./MobileMenu";
import DesktopMenu from "./DesktopMenu";
import {
  SearchIcon,
  UserIcon,
  HeartIcon,
  CartIcon,
  CloseIcon,
} from "./icons";
import { MenuIcon } from "@/components/Navigation/icons";
import { useAppSelector } from "@/redux/store";
import { useAuth } from "@/app/context/AuthContext";
import { useNotificationWebSocket } from "@/hooks/useNotificationWebSocket";
import { setUnreadCount, setNotifications } from "@/redux/features/notification-slice";
import { notificationService } from "@/services/notificationService";
import NotificationIcon from "@/components/Notifications/NotificationIcon";
import NotificationSheet from "@/components/Notifications/NotificationSheet";
import AuthenticatedSidebar from "@/components/Navigation/AuthenticatedSidebar";
import { navigationConfig } from "@/components/Navigation/config";

type HeaderSetting = {
  headerText?: string | null;
  headerLogo?: string | null;
};

type IProps = {
  headerData?: HeaderSetting | null;
};

const MainHeader = ({ headerData }: IProps) => {
  const dispatch = useDispatch();
  const [navigationOpen, setNavigationOpen] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [stickyMenu, setStickyMenu] = useState(false);
  const [isNotificationSheetOpen, setIsNotificationSheetOpen] = useState(false);
  const { handleCartClick, cartCount } = useCart();
  const { user, logout, isAdmin } = useAuth();
  const wishlistCount = useAppSelector((state) => state.wishlistReducer).items?.length;
  const unreadCount = useAppSelector((state) => state.notificationReducer.unreadCount);

  // WebSocket for live notifications
  useNotificationWebSocket({ enabled: !!user });

  // Fetch initial unread count and recent notifications when user logs in
  useEffect(() => {
    if (!user) return;
    notificationService.getUnreadCount()
      .then(({ count }) => dispatch(setUnreadCount(count)))
      .catch(() => {});
    notificationService.getNotifications(1)
      .then(({ results }) => dispatch(setNotifications(results)))
      .catch(() => {});
  }, [user, dispatch]);

  // Sticky menu
  useEffect(() => {
    const handleStickyMenu = () => setStickyMenu(window.scrollY >= 80);
    window.addEventListener("scroll", handleStickyMenu);
    return () => window.removeEventListener("scroll", handleStickyMenu);
  }, []);

  // Close mobile menu on desktop resize
  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth >= 1280) {
        setNavigationOpen(false);
        setSidebarOpen(false);
      }
    };
    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  // Get sidebar navigation items based on user role
  const getSidebarItems = () => {
    if (!user) return [];
    return isAdmin ? navigationConfig.sidebarItems.admin : navigationConfig.sidebarItems.authenticated;
  };

  return (
    <>
      <header
        className={`fixed left-0 top-0 w-full z-50 bg-white transition-all ease-in-out duration-300 ${
          stickyMenu ? "shadow-sm" : ""
        }`}
      >
        {/* Topbar */}
        <div suppressHydrationWarning className="bg-dark py-2.5">
          <div suppressHydrationWarning className="px-4 mx-auto max-w-7xl sm:px-6 xl:px-0">
            <div suppressHydrationWarning className="flex justify-between">
              <div suppressHydrationWarning className="hidden lg:block">
                <p className="text-sm font-medium text-white">
                  {headerData?.headerText || "Get free delivery on orders over $100"}
                </p>
              </div>
              <div suppressHydrationWarning className="flex items-center divide-x divide-white/20">
                {user ? (
                  <>
                    <span className="pr-3 text-sm font-medium text-white/80">
                      Hello, {user.name || user.email}
                    </span>
                    <button
                      onClick={logout}
                      className="pl-3 text-sm font-medium text-white transition hover:text-blue-300 focus:outline-none"
                    >
                      Logout
                    </button>
                  </>
                ) : (
                  <>
                    <Link
                      href="/signup"
                      className="pr-3 text-sm font-medium text-white transition hover:text-blue-300"
                    >
                      Create an account
                    </Link>
                    <Link
                      href="/signin"
                      className="pl-3 text-sm font-medium text-white transition hover:text-blue-300"
                    >
                      Sign In
                    </Link>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Main Header */}
        <div suppressHydrationWarning className="px-4 mx-auto max-w-7xl sm:px-6 xl:px-0">
          <div suppressHydrationWarning className="flex items-center justify-between py-4 xl:py-0">
            {/* Logo */}
            <div suppressHydrationWarning>
              <Link className="block py-2 shrink-0" href="/">
                <Image
                  src={headerData?.headerLogo || "/images/logo/brand-mark.svg"}
                  alt="Logo"
                  width={36}
                  height={36}
                  priority
                />
              </Link>
            </div>

            {/* Desktop Menu - Show for unauthenticated users or hide on smaller screens */}
            <div suppressHydrationWarning className="hidden xl:block">
              {!user && <DesktopMenu menuData={menuData} stickyMenu={stickyMenu} />}
            </div>

            {/* Action Buttons */}
            <div className="flex items-center gap-3">
              <Link
                href={user ? "/account" : "/signin"}
                className="transition hover:text-blue focus:outline-none"
                aria-label="Account"
              >
                <UserIcon />
              </Link>

              <Link
                href="/wishlist"
                className="relative text-gray-700 transition hover:text-blue focus:outline-none"
                aria-label="Wishlist"
              >
                <HeartIcon />
                <span className="absolute -top-1.5 -right-1.5 w-[18px] h-[18px] text-white bg-red-600 text-[10px] font-normal rounded-full inline-flex items-center justify-center">
                  {wishlistCount}
                </span>
              </Link>

              {/* Notification Bell — authenticated only */}
              {user && (
                <NotificationIcon
                  count={unreadCount}
                  onClick={() => setIsNotificationSheetOpen(true)}
                />
              )}

              <button
                className="relative text-gray-700 transition hover:text-blue focus:outline-none"
                onClick={handleCartClick}
                aria-label="Cart"
              >
                <CartIcon />
                <span className="absolute -top-1.5 -right-1.5 w-[18px] h-[18px] text-white bg-red-600 text-[10px] font-normal rounded-full inline-flex items-center justify-center">
                  {cartCount || 0}
                </span>
              </button>

              {/* Mobile Menu Toggle - Show for unauthenticated users or sidebar toggle for authenticated */}
              {user ? (
                <button
                  className="transition xl:hidden focus:outline-none"
                  onClick={() => setSidebarOpen(!sidebarOpen)}
                  aria-label={sidebarOpen ? "Close sidebar" : "Open sidebar"}
                >
                  <MenuIcon />
                </button>
              ) : (
                <button
                  className="transition xl:hidden focus:outline-none"
                  onClick={() => setNavigationOpen(!navigationOpen)}
                  aria-label={navigationOpen ? "Close menu" : "Open menu"}
                >
                  {navigationOpen ? <CloseIcon /> : <MenuIcon />}
                </button>
              )}

              {/* Desktop Sidebar Toggle for authenticated users */}
              {user && (
                <button
                  className="hidden xl:block transition focus:outline-none"
                  onClick={() => setSidebarOpen(!sidebarOpen)}
                  aria-label={sidebarOpen ? "Close sidebar" : "Open sidebar"}
                >
                  <MenuIcon />
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Traditional Mobile Menu - Show only for unauthenticated users */}
      {!user && (
        <MobileMenu
          headerLogo={headerData?.headerLogo || null}
          isOpen={navigationOpen}
          onClose={() => setNavigationOpen(false)}
          menuData={menuData}
        />
      )}

      {/* Authenticated Sidebar - Show only for authenticated users */}
      {user && (
        <AuthenticatedSidebar
          isOpen={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
          user={user}
          navigationItems={getSidebarItems()}
        />
      )}

      <NotificationSheet
        isOpen={isNotificationSheetOpen}
        onClose={() => setIsNotificationSheetOpen(false)}
      />
    </>
  );
};

export default MainHeader;
