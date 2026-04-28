"use client";

import { useState } from "react";
import { ProductVariant } from "@/types/product";
import Image from "next/image";

interface VariantSelectorProps {
  variants: ProductVariant[];
  selectedVariant?: ProductVariant;
  onVariantChange: (variant: ProductVariant) => void;
  showImages?: boolean;
  className?: string;
}

export function VariantSelector({
  variants,
  selectedVariant,
  onVariantChange,
  showImages = true,
  className = ""
}: VariantSelectorProps) {
  // Group variants by color and size
  const colors = [...new Set(variants.map(v => v.color).filter((color): color is string => color !== null))];
  const sizes = [...new Set(variants.map(v => v.size).filter((size): size is string => size !== null))];
  
  const [selectedColor, setSelectedColor] = useState(
    selectedVariant?.color || variants.find(v => v.is_default)?.color || colors[0]
  );
  const [selectedSize, setSelectedSize] = useState(
    selectedVariant?.size || variants.find(v => v.is_default)?.size || sizes[0]
  );

  // Find the variant that matches current selections
  const currentVariant = variants.find(
    v => v.color === selectedColor && v.size === selectedSize
  ) || variants.find(v => v.color === selectedColor) || variants[0];

  const handleColorChange = (color: string) => {
    setSelectedColor(color);
    // Find a variant with this color (prefer same size if available)
    const newVariant = variants.find(v => v.color === color && v.size === selectedSize) ||
                      variants.find(v => v.color === color);
    if (newVariant) {
      setSelectedSize(newVariant.size || selectedSize || '');
      onVariantChange(newVariant);
    }
  };

  const handleSizeChange = (size: string) => {
    setSelectedSize(size);
    // Find a variant with this size (prefer same color if available)
    const newVariant = variants.find(v => v.size === size && v.color === selectedColor) ||
                      variants.find(v => v.size === size);
    if (newVariant) {
      setSelectedColor(newVariant.color || selectedColor || '');
      onVariantChange(newVariant);
    }
  };

  if (variants.length <= 1) {
    return null; // No need to show selector for single variant
  }

  return (
    <div className={`space-y-4 ${className}`}>
      {/* Color Selection */}
      {colors.length > 0 && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Color: {selectedColor}
          </label>
          <div className="flex flex-wrap gap-2">
            {colors.map((color) => {
              const colorVariant = variants.find(v => v.color === color);
              const isSelected = selectedColor === color;
              const isAvailable = colorVariant && colorVariant.quantity > 0;
              
              return (
                <button
                  key={color}
                  onClick={() => isAvailable && handleColorChange(color)}
                  disabled={!isAvailable}
                  className={`
                    relative w-12 h-12 rounded-lg border-2 transition-all
                    ${isSelected 
                      ? 'border-blue ring-2 ring-blue ring-offset-2' 
                      : 'border-gray-300 hover:border-gray-400'
                    }
                    ${!isAvailable 
                      ? 'opacity-50 cursor-not-allowed' 
                      : 'cursor-pointer'
                    }
                  `}
                  title={`${color}${!isAvailable ? ' (Out of stock)' : ''}`}
                >
                  {showImages && colorVariant?.image ? (
                    <Image
                      src={colorVariant.image}
                      alt={color || 'Product variant'}
                      fill
                      className="object-cover rounded-md"
                    />
                  ) : (
                    <div 
                      className="w-full h-full rounded-md"
                      style={{ 
                        backgroundColor: color?.toLowerCase().includes('white') ? '#f8f9fa' :
                                        color?.toLowerCase().includes('black') ? '#212529' :
                                        color?.toLowerCase().includes('red') ? '#dc3545' :
                                        color?.toLowerCase().includes('blue') ? '#0d6efd' :
                                        color?.toLowerCase().includes('green') ? '#198754' :
                                        color?.toLowerCase().includes('yellow') ? '#ffc107' :
                                        color?.toLowerCase().includes('purple') ? '#6f42c1' :
                                        color?.toLowerCase().includes('pink') ? '#d63384' :
                                        color?.toLowerCase().includes('orange') ? '#fd7e14' :
                                        color?.toLowerCase().includes('gray') || color?.toLowerCase().includes('grey') ? '#6c757d' :
                                        '#e9ecef'
                      }}
                    />
                  )}
                  {!isAvailable && (
                    <div className="absolute inset-0 bg-white bg-opacity-50 flex items-center justify-center rounded-md">
                      <span className="text-xs text-gray-600">✕</span>
                    </div>
                  )}
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* Size Selection */}
      {sizes.length > 0 && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Size: {selectedSize}
          </label>
          <div className="flex flex-wrap gap-2">
            {sizes.map((size) => {
              const sizeVariant = variants.find(v => v.size === size && v.color === selectedColor) ||
                                 variants.find(v => v.size === size);
              const isSelected = selectedSize === size;
              const isAvailable = sizeVariant && sizeVariant.quantity > 0;
              
              return (
                <button
                  key={size}
                  onClick={() => isAvailable && handleSizeChange(size)}
                  disabled={!isAvailable}
                  className={`
                    px-4 py-2 text-sm font-medium rounded-lg border transition-all
                    ${isSelected 
                      ? 'border-blue bg-blue text-white' 
                      : 'border-gray-300 bg-white text-gray-700 hover:border-gray-400'
                    }
                    ${!isAvailable 
                      ? 'opacity-50 cursor-not-allowed line-through' 
                      : 'cursor-pointer'
                    }
                  `}
                  title={!isAvailable ? 'Out of stock' : ''}
                >
                  {size}
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* Stock Information */}
      {currentVariant && (
        <div className="text-sm text-gray-600">
          {currentVariant.quantity > 0 ? (
            currentVariant.quantity <= 5 ? (
              <span className="text-orange-600">
                Only {currentVariant.quantity} left in stock
              </span>
            ) : (
              <span className="text-green-600">In stock</span>
            )
          ) : (
            <span className="text-red-600">Out of stock</span>
          )}
        </div>
      )}
    </div>
  );
}

export default VariantSelector;