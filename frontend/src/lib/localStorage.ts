/**
 * LocalStorage service for managing cart and wishlist when user is not logged in.
 * Provides methods to get, set, and sync items from localStorage.
 */

const CART_KEY = 'technova_cart';
const WISHLIST_KEY = 'technova_wishlist';

export interface LocalCartItem {
  product_id: string;
  quantity: number;
  color?: string;
  size?: string;
}

export interface LocalWishlistItem {
  product_id: string;
  color?: string;
}

/**
 * Get cart items from localStorage
 */
export const getLocalCart = (): LocalCartItem[] => {
  if (typeof window === 'undefined') return [];
  try {
    const cart = localStorage.getItem(CART_KEY);
    const parsed = cart ? JSON.parse(cart) : [];
    if (!Array.isArray(parsed)) return [];
    return parsed.map((item) => ({
      ...item,
      product_id: item?.product_id || item?.productId || "",
    })).filter((item) => Boolean(item.product_id));
  } catch {
    return [];
  }
};

/**
 * Set cart items in localStorage
 */
export const setLocalCart = (items: LocalCartItem[]): void => {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(CART_KEY, JSON.stringify(items));
  } catch (error) {
    console.error('Error saving cart to localStorage:', error);
  }
};

/**
 * Add item to local cart
 */
export const addToLocalCart = (item: LocalCartItem): LocalCartItem[] => {
  const cart = getLocalCart();
  const existingIndex = cart.findIndex(
    (i) => i.product_id === item.product_id && i.color === item.color && i.size === item.size
  );

  if (existingIndex >= 0) {
    cart[existingIndex].quantity += item.quantity;
  } else {
    cart.push(item);
  }

  setLocalCart(cart);
  return cart;
};

/**
 * Remove item from local cart
 */
export const removeFromLocalCart = (product_id: string, color?: string, size?: string): LocalCartItem[] => {
  const cart = getLocalCart();
  const filtered = cart.filter(
    (i) => !(i.product_id === product_id && i.color === color && i.size === size)
  );
  setLocalCart(filtered);
  return filtered;
};

/**
 * Update item quantity in local cart
 */
export const updateLocalCartQuantity = (product_id: string, quantity: number, color?: string, size?: string): LocalCartItem[] => {
  const cart = getLocalCart();
  const item = cart.find(
    (i) => i.product_id === product_id && i.color === color && i.size === size
  );
  if (item) {
    item.quantity = quantity;
    if (item.quantity <= 0) {
      return removeFromLocalCart(product_id, color, size);
    }
  }
  setLocalCart(cart);
  return cart;
};

/**
 * Clear local cart
 */
export const clearLocalCart = (): void => {
  setLocalCart([]);
};

/**
 * Get wishlist items from localStorage
 */
export const getLocalWishlist = (): LocalWishlistItem[] => {
  if (typeof window === 'undefined') return [];
  try {
    const wishlist = localStorage.getItem(WISHLIST_KEY);
    const parsed = wishlist ? JSON.parse(wishlist) : [];
    if (!Array.isArray(parsed)) return [];
    return parsed.map((item) => ({
      ...item,
      product_id: item?.product_id || item?.productId || "",
    })).filter((item) => Boolean(item.product_id));
  } catch {
    return [];
  }
};

/**
 * Set wishlist items in localStorage
 */
export const setLocalWishlist = (items: LocalWishlistItem[]): void => {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(WISHLIST_KEY, JSON.stringify(items));
  } catch (error) {
    console.error('Error saving wishlist to localStorage:', error);
  }
};

/**
 * Add item to local wishlist
 */
export const addToLocalWishlist = (item: LocalWishlistItem): LocalWishlistItem[] => {
  const wishlist = getLocalWishlist();
  const exists = wishlist.some((i) => i.product_id === item.product_id);
  
  if (!exists) {
    wishlist.push(item);
    setLocalWishlist(wishlist);
  }
  return wishlist;
};

/**
 * Remove item from local wishlist
 */
export const removeFromLocalWishlist = (product_id: string): LocalWishlistItem[] => {
  const wishlist = getLocalWishlist();
  const filtered = wishlist.filter((i) => i.product_id !== product_id);
  setLocalWishlist(filtered);
  return filtered;
};

/**
 * Toggle item in local wishlist
 */
export const toggleLocalWishlist = (product_id: string): { items: LocalWishlistItem[]; action: 'added' | 'removed' } => {
  const wishlist = getLocalWishlist();
  const exists = wishlist.some((i) => i.product_id === product_id);
  
  let action: 'added' | 'removed' = 'added';
  let updated: LocalWishlistItem[];
  
  if (exists) {
    updated = wishlist.filter((i) => i.product_id !== product_id);
    action = 'removed';
  } else {
    updated = [...wishlist, { product_id }];
  }
  
  setLocalWishlist(updated);
  return { items: updated, action };
};

/**
 * Check if product is in local wishlist
 */
export const isInLocalWishlist = (product_id: string): boolean => {
  const wishlist = getLocalWishlist();
  return wishlist.some((i) => i.product_id === product_id);
};

/**
 * Clear local wishlist
 */
export const clearLocalWishlist = (): void => {
  setLocalWishlist([]);
};

/**
 * Get all local storage data for syncing
 */
export const getLocalStorageData = (): { cart: LocalCartItem[]; wishlist: LocalWishlistItem[] } => {
  return {
    cart: getLocalCart(),
    wishlist: getLocalWishlist(),
  };
};
