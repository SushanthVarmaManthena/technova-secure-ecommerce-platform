"use client";

import { useState, useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import { formatPrice } from "@/utils/formatPrice";
import { wishlistService } from "@/services/wishlistService";
import { useAuth } from "@/app/context/AuthContext";
import { getLocalWishlist, removeFromLocalWishlist } from "@/lib/localStorage";
import toast from "react-hot-toast";
import { useDispatch } from "react-redux";
import { AppDispatch } from "@/redux/store";
import { setWishlistItems as setReduxWishlistItems } from "@/redux/features/wishlist-slice";
import { getPublicApiUrl } from "@/lib/env";

type WishlistItem = {
  id: string;
  product_id: string;
  product_title: string;
  product_slug: string;
  product_image: string | null;
  price: number | string;
  quantity: number;
  color: string | null;
};

const API_URL = getPublicApiUrl();

export default function WishlistPage() {
  const { user, loading: authLoading } = useAuth();
  const dispatch = useDispatch<AppDispatch>();
  const [items, setItems] = useState<WishlistItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading) fetchWishlist();
  }, [user, authLoading]);

  useEffect(() => {
    const handleSynced = () => fetchWishlist();
    window.addEventListener("cart-wishlist-synced", handleSynced);
    return () => window.removeEventListener("cart-wishlist-synced", handleSynced);
  }, [user]);

  const fetchWishlist = async () => {
    setLoading(true);
    try {
      if (!user) {
        const local = getLocalWishlist();
        if (local.length === 0) {
          setItems([]);
          return;
        }
        // Enrich offline items with product data from the public catalog API
        const res = await fetch(`${API_URL}/catalog/products/?page_size=100`);
        const data = await res.json();
        const allProducts: any[] = data.results || data;

        setItems(
          local.map((i) => {
            const product = allProducts.find((p: any) => p.id === i.product_id);
            if (product) {
              return {
                id: i.product_id,
                product_id: i.product_id,
                product_title: product.title,
                product_slug: product.slug,
                product_image: product.variants?.[0]?.image || null,
                price: Number(product.discounted_price) || Number(product.price),
                quantity: product.stock_quantity,
                color: i.color || null,
              };
            }
            return {
              id: i.product_id,
              product_id: i.product_id,
              product_title: "Saved item",
              product_slug: "",
              product_image: null,
              price: 0,
              quantity: 1,
              color: i.color || null,
            };
          })
        );
        dispatch(
          setReduxWishlistItems(
            local.map((i) => ({
              id: i.product_id,
              product_id: i.product_id,
              product_title: "",
              product_slug: "",
              product_image: null,
              price: 0,
              quantity: 1,
              color: i.color || null,
              user: "",
              product: {} as any,
              created_at: "",
              updated_at: "",
            }))
          )
        );
        return;
      }

      const data = await wishlistService.get();
      const fetchedItems = data.items || [];
      console.log("Fetched wishlist:", data.items);

      setItems(fetchedItems);
      dispatch(setReduxWishlistItems(fetchedItems));
    } catch (error) {
      console.error("Error fetching wishlist:", error);
      toast.error("Failed to load wishlist");
    } finally {
      setLoading(false);
    }
  };

  const removeFromWishlist = async (itemId: string, productId: string) => {
    try {
      if (!user) {
        removeFromLocalWishlist(productId);
        setItems((prev) => prev.filter((i) => i.product_id !== productId));
        dispatch(
          setReduxWishlistItems(
            getLocalWishlist().map((i) => ({
              id: i.product_id,
              product_id: i.product_id,
              product_title: "",
              product_slug: "",
              product_image: null,
              price: 0,
              quantity: 1,
              color: i.color || null,
              user: "",
              product: {} as any,
              created_at: "",
              updated_at: "",
            }))
          )
        );
        toast.success("Item removed from wishlist");
        return;
      }
      const data = await wishlistService.removeItem(itemId, productId);
      const updatedItems = data.items || [];
      setItems(updatedItems);
      dispatch(setReduxWishlistItems(updatedItems));
      toast.success("Item removed from wishlist");
    } catch (error) {
      console.error("Error removing from wishlist:", error);
      toast.error("Failed to remove item");
    }
  };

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

  if (items.length === 0) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="text-center py-20">
            <h2 className="font-bold text-3xl text-dark mb-4">Your wishlist is empty</h2>
            <p className="text-dark-4 mb-8">Save your favorite items for later</p>
            <Link
              href="/products"
              className="inline-block px-8 py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors"
            >
              Browse Products
            </Link>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="pb-20">
      <div className="container">
        <h2 className="font-bold text-3xl text-dark mb-8">Wishlist</h2>

        <div className="bg-white rounded-xl border border-gray-3 overflow-hidden">
          <div className="grid grid-cols-6 gap-4 p-4 border-b border-gray-3 font-semibold text-dark text-sm">
            <div className="col-span-2">Product</div>
            <div>Price</div>
            <div>Status</div>
            <div></div>
          </div>

          {items.map((item) => (
            <div key={item.id} className="grid grid-cols-6 gap-4 p-4 border-b border-gray-3 items-center">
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
                    {item.product_slug ? (
                      <Link href={`/products/${item.product_slug}`} className="hover:text-blue">
                        {item.product_title}
                      </Link>
                    ) : (
                      <span>{item.product_title}</span>
                    )}
                  </h3>
                  {item.color && <p className="text-sm text-dark-4">Color: {item.color}</p>}
                </div>
              </div>

              <div className="text-dark font-medium">
                {Number(item.price) > 0 ? formatPrice(Number(item.price)) : "—"}
              </div>

              <div>
                {item.quantity > 0 ? (
                  <span className="text-green-500">In Stock</span>
                ) : (
                  <span className="text-dark-4 text-sm">Unknown</span>
                )}
              </div>

              <div className="flex gap-2">
                <button
                  onClick={() => removeFromWishlist(item.id, item.product_id)}
                  className="text-red-500 hover:text-red-600 text-sm"
                >
                  Remove
                </button>
                {item.product_slug && (
                  <Link
                    href={`/products/${item.product_slug}`}
                    className="px-4 py-2 bg-blue text-white text-sm font-medium rounded-lg hover:bg-blue-dark transition-colors"
                  >
                    View
                  </Link>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
