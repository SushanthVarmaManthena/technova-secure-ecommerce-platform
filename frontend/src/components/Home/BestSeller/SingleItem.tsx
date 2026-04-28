"use client";
import React from "react";
import Link from "next/link";
import Image from "next/image";
import { Product } from "@/types/product";
import { useModalContext } from "@/app/context/QuickViewModalContext";
import { useDispatch } from "react-redux";
import { AppDispatch, useAppSelector } from "@/redux/store";
import { updateQuickView } from "@/redux/features/quickView-slice";
import { addItemToWishlist } from "@/redux/features/wishlist-slice";
import { useCart } from "@/hooks/useCart";
import ActionBtn from "./ActionBtn";
import { formatPrice } from "@/utils/formatPrice";
import AddToCartButton from "@/components/Common/AddToCartButton";

const SingleItem = ({ item }: { item: Product }) => {
  const defaultVariant = item?.variants?.find(
    (variant) => variant.is_default
  );
  const { openModal } = useModalContext();
  const dispatch = useDispatch<AppDispatch>();
  const { cartDetails } = useCart();
  const wishlistItems = useAppSelector((state) => state.wishlistReducer.items);

  const isAlradyAdded = Object.values(cartDetails ?? {}).some(
    (cartItem) => cartItem.id === item.id
  )
    ? true
    : false;

  const isAlradyWishListed = Object.values(wishlistItems ?? {}).some(
    (wishlistItem) => wishlistItem.id === item.id
  )
    ? true
    : false;

  // update the QuickView state
  const handleQuickViewUpdate = () => {
    dispatch(updateQuickView({ ...item }));
    openModal();
  };

  const handleItemToWishList = () => {
    dispatch(
      addItemToWishlist({
        id: item.id,
        user: "",
        product: item as any,
        product_id: item.id,
        product_title: item.title,
        product_slug: item.slug,
        product_image: defaultVariant?.image || null,
        price: item.discounted_price ?? item.price,
        quantity: item.stock_quantity,
        color: defaultVariant?.color || null,
        created_at: item.created_at,
        updated_at: item.updated_at,
      })
    );
  };

  return (
    <div className="group">
      <div className="relative overflow-hidden rounded-xl bg-[#F6F7FB] min-h-[403px]">
        <div className="text-center px-4 py-7.5">
          <h3 className="font-semibold text-lg text-dark ease-out duration-200 hover:text-blue mb-1.5">
            <Link href={`/products/${item?.slug}`}>{item.title}</Link>
          </h3>

          <span className="flex items-center justify-center gap-2 text-base font-medium">
            <span className="text-dark">
              {formatPrice(Number(item.discounted_price) || Number(item.price))}
            </span>
            {item.discounted_price && (
              <span className="line-through text-dark-4 ">
                {formatPrice(Number(item.price))}
              </span>
            )}
          </span>
        </div>
        <div className="flex items-center justify-center">
          <Link href={`/products/${item?.slug}`}>
            <Image
              src={defaultVariant?.image ? defaultVariant.image : ""}
              alt={item.title || "product-image"}
              width={280}
              height={280}
            />
          </Link>
        </div>

        <div className="absolute right-0 bottom-0  w-full flex flex-col gap-2 p-5.5 ease-linear duration-300 group-hover:translate-x-0 translate-x-full">
          <ActionBtn
            handleClick={handleQuickViewUpdate}
            text="Quick View"
            icon={"quick-view"}
          />

          {isAlradyAdded ? (
            <ActionBtn text="Checkout" icon="check-out" />
          ) : (
            <div className="w-full">
              <AddToCartButton
                product={item}
                variant={defaultVariant}
                size="sm"
                className="w-full text-sm"
              />
            </div>
          )}

          <ActionBtn
            handleClick={handleItemToWishList}
            text="Add to Wishlist"
            icon="wishlist"
            addedToWishlist={isAlradyWishListed}
          />
        </div>
      </div>
    </div>
  );
};

export default SingleItem;

//   return (
//     <div className="group">
//       <div className="relative overflow-hidden rounded-xl bg-[#F6F7FB] min-h-[403px]">
//         <div className="text-center px-4 py-7.5">
//           <h3 className="font-semibold text-lg text-dark ease-out duration-200 hover:text-blue mb-1.5">
//             <Link href={`/products/${item?.slug}`}>{item.title}</Link>
//           </h3>

//           <span className="flex items-center justify-center gap-2 text-base font-medium">
//             <span className="text-dark">
//               {formatPrice(Number(item.discounted_price) || Number(item.price))}
//             </span>
//             {item.discounted_price && (
//               <span className="line-through text-dark-4 ">
//                 {formatPrice(Number(item.price))}
//               </span>
//             )}
//           </span>
//         </div>
//         <div className="flex items-center justify-center">
//           <Link href={`/products/${item?.slug}`}>
//             <Image
//               src={defaultVariant?.image ? defaultVariant.image : ""}
//               alt={item.title || "product-image"}
//               width={280}
//               height={280}
//             />
//           </Link>
//         </div>

//         <div className="absolute right-0 bottom-0  w-full flex flex-col gap-2 p-5.5 ease-linear duration-300 group-hover:translate-x-0 translate-x-full">
//           <ActionBtn
//             handleClick={handleQuickViewUpdate}
//             text="Quick View"
//             icon={"quick-view"}
//           />

//           {isAlradyAdded ? (
//             <ActionBtn text="Checkout" icon="check-out" />
//           ) : (
//             <ActionBtn
//               handleClick={() => {
//                 handleAddToCart();
//               }}
//               text="Add to cart"
//               icon="cart"
//               isDisabled={item.stock_quantity < 1 ? true : false}
//             />
//           )}

//           <ActionBtn
//             handleClick={handleItemToWishList}
//             text="Add to Wishlist"
//             icon="wishlist"
//             addedToWishlist={isAlradyWishListed}
//           />
//         </div>
//       </div>
//     </div>
//   );
// };

// export default SingleItem;
