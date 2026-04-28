"use client";
import { useModalContext } from "@/app/context/QuickViewModalContext";
import { EyeIcon } from "@/assets/icons";
import { updateQuickView } from "@/redux/features/quickView-slice";
import { AppDispatch } from "@/redux/store";
import { Product } from "@/types/product";
import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useDispatch } from "react-redux";
import WishlistButton from "../Wishlist/AddWishlistButton";
import { formatPrice } from "@/utils/formatPrice";
import Tooltip from "./Tooltip";
import { calculateDiscountPercentage } from "@/utils/calculateDiscountPercentage";
import AddToCartButton from "./AddToCartButton";

type Props = {
  bgClr?: string;
  item: Product;
};

const ProductItem = ({ item, bgClr = "[#F6F7FB]" }: Props) => {
  const defaultVariant = item?.variants?.find(
    (variant) => variant.is_default
  );
  const { openModal } = useModalContext();
  const dispatch = useDispatch<AppDispatch>();

  const pathUrl = usePathname();

  const handleQuickViewUpdate = () => {
    dispatch(updateQuickView({ ...item }));
  };

  return (
    <div className="group">
      <div
        className={`relative overflow-hidden border border-gray-3 flex items-center justify-center rounded-xl bg-${bgClr} min-h-[270px] mb-4`}
      >
        <Link
          href={`${pathUrl.includes("products")
            ? `${item?.slug}`
            : `products/${item?.slug}`
            }`}
        >
          <Image
            src={defaultVariant?.image ? defaultVariant.image : ""}
            alt={item.title || "product-image"}
            width={250}
            height={250}
          />
        </Link>
        <div className="absolute top-2 right-2">
          {item.stock_quantity < 1 ? (
            <span className="px-2 py-1 text-xs font-medium text-white bg-red-500 rounded-full">
              Out of Stock
            </span>
          ) : item?.discounted_price && Number(item?.discounted_price) > 0 ? (
            <span className="px-2 py-1 text-xs font-medium text-white rounded-full bg-blue">
              {calculateDiscountPercentage(Number(item.discounted_price), Number(item.price))}%
              OFF
            </span>
          ) : null}
        </div>

        <div className="absolute left-0 bottom-0 translate-y-full w-full flex items-center justify-center gap-2.5 pb-5 ease-linear duration-200 group-hover:translate-y-0">
          <Tooltip content="Quick View" placement="top">
            <button
              className="border border-gray-3 h-[38px] w-[38px] rounded-lg flex items-center justify-center text-dark bg-white hover:text-blue"
              onClick={() => {
                openModal();
                handleQuickViewUpdate();
              }}
            >
              <EyeIcon />
            </button>
          </Tooltip>

          <AddToCartButton
            product={item}
            variant={defaultVariant}
            size="sm"
            className="h-[38px] text-custom-sm"
          />
          
          <WishlistButton
            item={item}
          />
        </div>
      </div>

      <h3 className="font-semibold text-dark ease-out text-base duration-200 hover:text-blue mb-1.5 line-clamp-1">
        <Link
          href={`${pathUrl.includes("products")
            ? `${item?.slug}`
            : `products/${item?.slug}`
            }`}
        >
          {" "}
          {item.title}{" "}
        </Link>
      </h3>

      <span className="flex items-center gap-2 text-base font-medium">
        {item.discounted_price && (
          <span className="line-through text-dark-4">
            {formatPrice(Number(item.price))}
          </span>
        )}
        <span className="text-dark">
          {formatPrice(Number(item.discounted_price) || Number(item.price))}
        </span>
      </span>
    </div>
  );
};

export default ProductItem;