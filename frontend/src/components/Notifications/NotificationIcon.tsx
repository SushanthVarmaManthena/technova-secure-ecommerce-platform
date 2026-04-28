"use client";

interface NotificationIconProps {
  count: number;
  onClick: () => void;
}

const BellIcon = () => (
  <svg
    xmlns="http://www.w3.org/2000/svg"
    width="22"
    height="22"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.8"
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
  >
    <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
    <path d="M13.73 21a2 2 0 0 1-3.46 0" />
  </svg>
);

const NotificationIcon = ({ count, onClick }: NotificationIconProps) => {
  const badgeLabel = count > 99 ? "99+" : String(count);
  const showBadge = count > 0;

  return (
    <button
      className="relative text-gray-700 transition hover:text-blue focus:outline-none"
      onClick={onClick}
      aria-label={`Notifications${showBadge ? `, ${badgeLabel} unread` : ""}`}
    >
      <BellIcon />
      {showBadge && (
        <span className="absolute -top-1.5 -right-1.5 w-[18px] h-[18px] text-white bg-red-600 text-[10px] font-normal rounded-full inline-flex items-center justify-center">
          {badgeLabel}
        </span>
      )}
    </button>
  );
};

export default NotificationIcon;
