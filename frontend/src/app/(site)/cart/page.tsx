"use client";

import { useState, useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import { formatPrice } from "@/utils/formatPrice";

import { cartService } from "@/services/cartService";
import toast from "react-hot-toast";

type CartItem = {
  id: string;
  product_id: string;
  product_title: string;
  product_slug: string;
  product_image: string | null;
  price: number;
  quantity: number;
  color: string | null;
  size: string | null;
  stock_quantity?: number;
};

export default function CartPage() {
  const [items, setItems] = useState<CartItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [updatingItems, setUpdatingItems] = useState<Set<string>>(new Set());
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      setError(null);
      const data = await cartService.get();
      console.log("Cart data:", data);
      setItems(data.items || []);
    } catch (error) {
      console.error("Error fetching cart:", error);
      setError("Failed to load cart. Please try again.");
      toast.error("Failed to load cart");
    } finally {
      setLoading(false);
    }
  };

  const updateQuantity = async (itemId: string, quantity: number) => {
    if (quantity <= 0) {
      return removeItem(itemId);
    }

    // Check stock availability
    const item = items.find(i => i.id === itemId);
    if (item?.stock_quantity && quantity > item.stock_quantity) {
      toast.error(`Only ${item.stock_quantity} items available in stock`);
      return;
    }

    setUpdatingItems(prev => new Set(prev).add(itemId));
    try {
      const data = await cartService.updateItem(itemId, quantity);
      setItems(data.items || []);
      toast.success("Quantity updated");
    } catch (error) {
      console.error("Error updating quantity:", error);
      toast.error("Failed to update quantity");
    } finally {
      setUpdatingItems(prev => {
        const newSet = new Set(prev);
        newSet.delete(itemId);
        return newSet;
      });
    }
  };

  const removeItem = async (itemId: string) => {
    setUpdatingItems(prev => new Set(prev).add(itemId));
    try {
      const data = await cartService.removeItem(itemId);
      setItems(data.items || []);
      toast.success("Item removed from cart");
    } catch (error) {
      console.error("Error removing item:", error);
      toast.error("Failed to remove item");
    } finally {
      setUpdatingItems(prev => {
        const newSet = new Set(prev);
        newSet.delete(itemId);
        return newSet;
      });
    }
  };

  const cartTotal = items.reduce((total, item) => total + item.price * item.quantity, 0);

  if (loading) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="flex items-center justify-center min-h-[400px]">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
          </div>
        </div>
      </section>
    );
  }

  if (error && items.length === 0) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="text-center py-20">
            <div className="w-32 h-32 mx-auto mb-6 bg-red-50 rounded-full flex items-center justify-center">
              <svg className="w-16 h-16 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
            </div>
            <h2 className="font-bold text-3xl text-dark mb-4">Something went wrong</h2>
            <p className="text-dark-4 mb-8">{error}</p>
            <button
              onClick={fetchCart}
              className="inline-block px-8 py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors"
            >
              Try Again
            </button>
          </div>
        </div>
      </section>
    );
  }

  if (items.length === 0) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="text-center py-20">
            <div className="w-32 h-32 mx-auto mb-6 bg-gray-100 rounded-full flex items-center justify-center">
              <svg className="w-16 h-16 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-1.5 6M7 13l-1.5-6M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
              </svg>
            </div>
            <h2 className="font-bold text-3xl text-dark mb-4">Your cart is empty</h2>
            <p className="text-dark-4 mb-8 max-w-md mx-auto">
              Looks like you haven't added anything to your cart yet. Start shopping to find amazing products!
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link
                href="/products"
                className="inline-block px-8 py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors"
              >
                Browse Products
              </Link>
              <Link
                href="/"
                className="inline-block px-8 py-3 border border-gray-3 text-dark font-medium rounded-lg hover:border-blue hover:text-blue transition-colors"
              >
                Back to Home
              </Link>
            </div>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="pb-20">
      <div className="container">
        <h2 className="font-bold text-3xl text-dark mb-8">Shopping Cart</h2>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <div className="bg-white rounded-xl border border-gray-3 overflow-hidden">
              <div className="grid grid-cols-6 gap-4 p-4 border-b border-gray-3 font-semibold text-dark text-sm">
                <div className="col-span-2">Product</div>
                <div>Price</div>
                <div>Quantity</div>
                <div>Total</div>
                <div></div>
              </div>

              {items.map((item) => {
                const isUpdating = updatingItems.has(item.id);
                return (
                <div key={item.id} className={`grid grid-cols-6 gap-4 p-4 border-b border-gray-3 items-center ${isUpdating ? 'opacity-50' : ''}`}>
                  <div className="col-span-2 flex items-center gap-4">
                    <div className="w-20 h-20 relative bg-[#F6F7FB] rounded-lg overflow-hidden">
                      <Image
                        src={item.product_image || "/images/products/placeholder.jpg"}
                        alt={item.product_title}
                        fill
                        className="object-cover"
                      />
                    </div>
                    <div>
                      <h3 className="font-medium text-dark">
                        <Link href={`/products/${item.product_slug}`} className="hover:text-blue">
                          {item.product_title}
                        </Link>
                      </h3>
                      {item.color && <p className="text-sm text-dark-4">Color: {item.color}</p>}
                      {item.size && <p className="text-sm text-dark-4">Size: {item.size}</p>}
                      {item.stock_quantity !== undefined && (
                        <p className={`text-sm ${item.stock_quantity > 0 ? 'text-green-600' : 'text-red-500'}`}>
                          {item.stock_quantity > 0 ? `${item.stock_quantity} in stock` : 'Out of stock'}
                        </p>
                      )}
                    </div>
                  </div>

                  <div className="text-dark font-medium">
                    {formatPrice(item.price)}
                  </div>

                  <div>
                    <div className="flex items-center border border-gray-3 rounded-lg w-fit">
                      <button
                        onClick={() => updateQuantity(item.id, item.quantity - 1)}
                        disabled={item.quantity <= 1 || isUpdating}
                        className="w-10 h-10 flex items-center justify-center text-dark hover:text-blue disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        -
                      </button>
                      <span className="w-10 text-center">{item.quantity}</span>
                      <button
                        onClick={() => updateQuantity(item.id, item.quantity + 1)}
                        disabled={(item.stock_quantity !== undefined && item.quantity >= item.stock_quantity) || isUpdating}
                        className="w-10 h-10 flex items-center justify-center text-dark hover:text-blue disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        +
                      </button>
                    </div>
                    {item.stock_quantity !== undefined && item.quantity >= item.stock_quantity && (
                      <p className="text-xs text-orange-500 mt-1">Max quantity reached</p>
                    )}
                  </div>

                  <div className="text-dark font-medium">
                    {formatPrice(item.price * item.quantity)}
                  </div>

                  <div>
                    <button
                      onClick={() => removeItem(item.id)}
                      disabled={isUpdating}
                      className="text-red-500 hover:text-red-600 text-xl disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {isUpdating ? (
                        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-red-500"></div>
                      ) : (
                        '×'
                      )}
                    </button>
                  </div>
                </div>
                );
              })}
            </div>
          </div>

          <div>
            <div className="bg-white rounded-xl border border-gray-3 p-6">
              <h3 className="font-semibold text-xl text-dark mb-4">Cart Summary</h3>

              <div className="space-y-3 mb-6">
                <div className="flex justify-between text-dark-4">
                  <span>Subtotal</span>
                  <span>{formatPrice(cartTotal)}</span>
                </div>
                <div className="flex justify-between text-dark-4">
                  <span>Shipping</span>
                  <span>Calculated at checkout</span>
                </div>
                <div className="border-t border-gray-3 pt-3 flex justify-between font-semibold text-dark text-lg">
                  <span>Total</span>
                  <span>{formatPrice(cartTotal)}</span>
                </div>
              </div>

              <Link
                href="/checkout"
                className="block w-full py-3 bg-blue text-white text-center font-medium rounded-lg hover:bg-blue-dark transition-colors"
              >
                Proceed to Checkout
              </Link>

              <Link
                href="/products"
                className="block w-full py-3 mt-3 border border-gray-3 text-dark text-center font-medium rounded-lg hover:border-blue hover:text-blue transition-colors"
              >
                Continue Shopping
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
