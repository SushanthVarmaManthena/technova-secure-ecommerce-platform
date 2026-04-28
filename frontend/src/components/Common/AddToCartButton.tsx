"use client";

import { useState } from "react";
import { useAppDispatch, useAppSelector } from "@/redux/hooks";
import { addToCart, selectCartLoading, selectCartError } from "@/redux/features/cart-slice";
import { Product, ProductVariant } from "@/types/product";
import toast from "react-hot-toast";

interface AddToCartButtonProps {
  product: Product;
  variant?: ProductVariant;
  quantity?: number;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
  showQuantitySelector?: boolean;
  onSuccess?: () => void;
  onError?: (error: string) => void;
  disabled?: boolean;
}

// Size classes for different button sizes
const getSizeClasses = (size: 'sm' | 'md' | 'lg') => {
  switch (size) {
    case 'sm':
      return 'px-3 py-2 text-sm';
    case 'lg':
      return 'px-8 py-4 text-lg';
    default:
      return 'px-6 py-3 text-base';
  }
};

// Quantity selector component
const QuantitySelector = ({ 
  value, 
  onChange, 
  max, 
  disabled 
}: { 
  value: number; 
  onChange: (value: number) => void; 
  max: number; 
  disabled?: boolean; 
}) => {
  return (
    <div className="flex items-center border border-gray-300 rounded-lg">
      <button
        type="button"
        onClick={() => onChange(Math.max(1, value - 1))}
        disabled={disabled || value <= 1}
        className="px-3 py-1 text-gray-600 hover:text-gray-800 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        -
      </button>
      <input
        type="number"
        value={value}
        onChange={(e) => onChange(Math.max(1, Math.min(max, parseInt(e.target.value) || 1)))}
        disabled={disabled}
        className="w-16 text-center border-0 focus:ring-0 disabled:bg-gray-50"
        min="1"
        max={max}
      />
      <button
        type="button"
        onClick={() => onChange(Math.min(max, value + 1))}
        disabled={disabled || value >= max}
        className="px-3 py-1 text-gray-600 hover:text-gray-800 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        +
      </button>
    </div>
  );
};

// Loading spinner component
const Spinner = ({ size = 'sm' }: { size?: 'sm' | 'md' }) => {
  const sizeClass = size === 'sm' ? 'w-4 h-4' : 'w-6 h-6';
  return (
    <div className={`animate-spin rounded-full border-2 border-white border-t-transparent ${sizeClass}`} />
  );
};

export function AddToCartButton({
  product,
  variant,
  quantity = 1,
  size = 'md',
  className = '',
  showQuantitySelector = false,
  onSuccess,
  onError,
  disabled = false
}: AddToCartButtonProps) {
  const [selectedQuantity, setSelectedQuantity] = useState(quantity);
  const dispatch = useAppDispatch();
  const loading = useAppSelector(selectCartLoading);
  const error = useAppSelector(selectCartError);

  // Determine the variant to use (provided variant, default variant, or first variant)
  const activeVariant = variant || 
    product.variants?.find(v => v.is_default) || 
    product.variants?.[0];

  const handleAddToCart = async () => {
    if (product.stock_quantity < 1) {
      const message = "This product is out of stock!";
      toast.error(message);
      onError?.(message);
      return;
    }

    if (selectedQuantity > product.stock_quantity) {
      const message = `Only ${product.stock_quantity} items available in stock`;
      toast.error(message);
      onError?.(message);
      return;
    }

    try {
      await dispatch(addToCart({
        product_id: product.id,
        quantity: selectedQuantity,
        color: activeVariant?.color || undefined,
        size: activeVariant?.size || undefined
      })).unwrap();
      
      toast.success("Added to cart!");
      onSuccess?.();
    } catch (error: any) {
      const message = error || "Failed to add to cart";
      toast.error(message);
      onError?.(message);
    }
  };

  const isOutOfStock = product.stock_quantity < 1;
  const isLowStock = product.stock_quantity <= 5 && product.stock_quantity > 0;
  const isDisabled = loading || isOutOfStock || disabled;

  return (
    <div className="space-y-2">
      {showQuantitySelector && (
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-gray-700">Quantity:</label>
          <QuantitySelector
            value={selectedQuantity}
            onChange={setSelectedQuantity}
            max={product.stock_quantity}
            disabled={isDisabled}
          />
        </div>
      )}
      
      <button
        onClick={handleAddToCart}
        disabled={isDisabled}
        className={`
          ${getSizeClasses(size)}
          ${isOutOfStock 
            ? 'bg-gray-300 text-gray-500 cursor-not-allowed' 
            : 'bg-blue text-white hover:bg-blue-dark focus:bg-blue-dark'
          }
          font-medium rounded-lg transition-colors flex items-center justify-center gap-2
          disabled:opacity-50 disabled:cursor-not-allowed
          focus:outline-none focus:ring-2 focus:ring-blue focus:ring-offset-2
          ${className}
        `}
      >
        {loading ? (
          <Spinner size="sm" />
        ) : isOutOfStock ? (
          "Out of Stock"
        ) : (
          <>
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-1.5 6M7 13l-1.5-6M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
            </svg>
            Add to Cart
          </>
        )}
      </button>
      
      {isLowStock && !isOutOfStock && (
        <p className="text-xs text-orange-600">
          Only {product.stock_quantity} left in stock
        </p>
      )}

      {error && (
        <p className="text-xs text-red-600">
          {error}
        </p>
      )}
    </div>
  );
}

export default AddToCartButton;
