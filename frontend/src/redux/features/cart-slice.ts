import { createSelector, createSlice, PayloadAction, createAsyncThunk } from "@reduxjs/toolkit";
import { RootState } from "../store";
import { cartService, CartItem as ServiceCartItem } from "@/services/cartService";
import { saveCartToStorage, clearCartStorage } from "@/lib/cartStorage";

type InitialState = {
  items: CartItem[];
  shouldDisplayCart: boolean;
  loading: boolean;
  error: string | null;
  syncing: boolean;
  lastSyncTime: number | null;
};

export type CartItem = {
  id: string | number;
  name: string;
  price: number;
  quantity: number;
  currency?: string;
  image?: string;
  slug?: string;
  availableQuantity?: number;
  color?: string;
  size?: string;
  attribute?: any;
  // Legacy support
  title?: string;
  imgs?: {
    thumbnails: string[];
    previews: string[];
  };
  // Enhanced fields for offline support
  product_id?: string;
  product_title?: string;
  product_slug?: string;
  product_image?: string | null;
  stock_quantity?: number;
};

// Convert service cart item to Redux cart item
const convertServiceToReduxItem = (serviceItem: ServiceCartItem): CartItem => ({
  id: serviceItem.id,
  name: serviceItem.product_title,
  title: serviceItem.product_title,
  price: serviceItem.price,
  quantity: serviceItem.quantity,
  image: serviceItem.product_image || undefined,
  slug: serviceItem.product_slug,
  color: serviceItem.color || undefined,
  size: serviceItem.size || undefined,
  availableQuantity: serviceItem.stock_quantity,
  product_id: serviceItem.product_id,
  product_title: serviceItem.product_title,
  product_slug: serviceItem.product_slug,
  product_image: serviceItem.product_image,
  stock_quantity: serviceItem.stock_quantity,
});

const initialState: InitialState = {
  items: [],
  shouldDisplayCart: false,
  loading: false,
  error: null,
  syncing: false,
  lastSyncTime: null,
};

// Async thunks for cart operations
export const fetchCart = createAsyncThunk(
  'cart/fetchCart',
  async (_, { rejectWithValue }) => {
    try {
      const response = await cartService.get();
      return response.items || [];
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to fetch cart');
    }
  }
);

export const addToCart = createAsyncThunk(
  'cart/addItem',
  async (payload: { product_id: string; quantity: number; color?: string; size?: string }, { rejectWithValue }) => {
    try {
      const response = await cartService.addItem(
        payload.product_id,
        payload.quantity,
        payload.color,
        payload.size
      );
      return response.items || [];
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to add item to cart');
    }
  }
);

export const updateCartItem = createAsyncThunk(
  'cart/updateItem',
  async (payload: { itemId: string; quantity: number }, { rejectWithValue }) => {
    try {
      const response = await cartService.updateItem(payload.itemId, payload.quantity);
      return response.items || [];
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to update cart item');
    }
  }
);

export const removeFromCart = createAsyncThunk(
  'cart/removeItem',
  async (itemId: string, { rejectWithValue }) => {
    try {
      const response = await cartService.removeItem(itemId);
      return response.items || [];
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to remove item from cart');
    }
  }
);

export const syncCart = createAsyncThunk(
  'cart/sync',
  async (_, { rejectWithValue }) => {
    try {
      const response = await cartService.syncCart();
      return response.items || [];
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to sync cart');
    }
  }
);

export const clearCart = createAsyncThunk(
  'cart/clear',
  async (_, { rejectWithValue }) => {
    try {
      await cartService.clear();
      return [];
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to clear cart');
    }
  }
);

export const cart = createSlice({
  name: "cart",
  initialState,
  reducers: {
    // Legacy reducers for backward compatibility
    addItemToCart: (state, action: PayloadAction<CartItem>) => {
      const item = action.payload;
      const existingItem = state.items.find((i) => i.id === item.id);

      if (existingItem) {
        existingItem.quantity += item.quantity || 1;
      } else {
        state.items.push({
          ...item,
          quantity: item.quantity || 1,
        });
      }
      // Persist to localStorage
      saveCartToStorage(state.items);
    },
    removeItemFromCart: (state, action: PayloadAction<string | number>) => {
      const itemId = action.payload;
      state.items = state.items.filter((item) => item.id !== itemId);
      saveCartToStorage(state.items);
    },
    incrementItem: (state, action: PayloadAction<string | number>) => {
      const itemId = action.payload;
      const existingItem = state.items.find((item) => item.id === itemId);

      if (existingItem) {
        existingItem.quantity += 1;
        saveCartToStorage(state.items);
      }
    },
    decrementItem: (state, action: PayloadAction<string | number>) => {
      const itemId = action.payload;
      const existingItem = state.items.find((item) => item.id === itemId);

      if (existingItem && existingItem.quantity > 1) {
        existingItem.quantity -= 1;
        saveCartToStorage(state.items);
      }
    },
    updateCartItemQuantity: (
      state,
      action: PayloadAction<{ id: string | number; quantity: number }>
    ) => {
      const { id, quantity } = action.payload;
      const existingItem = state.items.find((item) => item.id === id);

      if (existingItem) {
        existingItem.quantity = quantity;
        saveCartToStorage(state.items);
      }
    },
    removeAllItemsFromCart: (state) => {
      state.items = [];
      clearCartStorage();
    },
    loadCartFromStorage: (state, action: PayloadAction<CartItem[]>) => {
      state.items = action.payload;
    },
    toggleCartModal: (state) => {
      state.shouldDisplayCart = !state.shouldDisplayCart;
    },
    setCartModalOpen: (state, action: PayloadAction<boolean>) => {
      state.shouldDisplayCart = action.payload;
    },
    // New reducers for enhanced functionality
    setSyncing: (state, action: PayloadAction<boolean>) => {
      state.syncing = action.payload;
    },
    setSyncTime: (state) => {
      state.lastSyncTime = Date.now();
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    clearError: (state) => {
      state.error = null;
    },
    syncCartSuccess: (state, action: PayloadAction<CartItem[]>) => {
      state.items = action.payload;
      state.syncing = false;
      state.lastSyncTime = Date.now();
      saveCartToStorage(state.items);
    },
    syncCartFailure: (state, action: PayloadAction<string>) => {
      state.syncing = false;
      state.error = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch cart
      .addCase(fetchCart.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchCart.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload.map(convertServiceToReduxItem);
        saveCartToStorage(state.items);
      })
      .addCase(fetchCart.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      // Add to cart
      .addCase(addToCart.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(addToCart.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload.map(convertServiceToReduxItem);
        saveCartToStorage(state.items);
      })
      .addCase(addToCart.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      // Update cart item
      .addCase(updateCartItem.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateCartItem.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload.map(convertServiceToReduxItem);
        saveCartToStorage(state.items);
      })
      .addCase(updateCartItem.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      // Remove from cart
      .addCase(removeFromCart.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(removeFromCart.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload.map(convertServiceToReduxItem);
        saveCartToStorage(state.items);
      })
      .addCase(removeFromCart.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      // Sync cart
      .addCase(syncCart.pending, (state) => {
        state.syncing = true;
        state.error = null;
      })
      .addCase(syncCart.fulfilled, (state, action) => {
        state.syncing = false;
        state.items = action.payload.map(convertServiceToReduxItem);
        state.lastSyncTime = Date.now();
        saveCartToStorage(state.items);
      })
      .addCase(syncCart.rejected, (state, action) => {
        state.syncing = false;
        state.error = action.payload as string;
      })
      // Clear cart
      .addCase(clearCart.fulfilled, (state) => {
        state.items = [];
        clearCartStorage();
      });
  }
});

// Selectors
export const selectCartItems = (state: RootState) => state.cartReducer.items;
export const selectCartLoading = (state: RootState) => state.cartReducer.loading;
export const selectCartError = (state: RootState) => state.cartReducer.error;
export const selectCartSyncing = (state: RootState) => state.cartReducer.syncing;
export const selectLastSyncTime = (state: RootState) => state.cartReducer.lastSyncTime;

export const selectShouldDisplayCart = (state: RootState) =>
  state.cartReducer.shouldDisplayCart;

export const selectCartCount = createSelector([selectCartItems], (items) => {
  return items.reduce((total, item) => total + item.quantity, 0);
});

export const selectCartDetails = createSelector([selectCartItems], (items) => {
  const details: Record<string | number, CartItem> = {};
  items.forEach((item) => {
    details[item.id] = item;
  });
  return details;
});

export const selectTotalPrice = createSelector([selectCartItems], (items) => {
  return items.reduce((total, item) => {
    return total + item.price * item.quantity;
  }, 0);
});

export const selectFormattedTotalPrice = createSelector(
  [selectTotalPrice],
  (totalPrice) => {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
    }).format(totalPrice / 100);
  }
);

export const {
  addItemToCart,
  removeItemFromCart,
  incrementItem,
  decrementItem,
  updateCartItemQuantity,
  removeAllItemsFromCart,
  loadCartFromStorage,
  toggleCartModal,
  setCartModalOpen,
  setSyncing,
  setSyncTime,
  setError,
  clearError,
  syncCartSuccess,
  syncCartFailure,
} = cart.actions;

export default cart.reducer;
