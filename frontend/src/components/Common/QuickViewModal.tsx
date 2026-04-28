"use client";
import { usePreviewSlider } from "@/app/context/PreviewSliderContext";
import { useModalContext } from "@/app/context/QuickViewModalContext";
import {
  CircleCheckIcon,
  CloseLine,
  FullScreenIcon,
  HeartIcon,
  MinusIcon,
  PlusIcon,
} from "@/assets/icons";
import { updateProductDetails } from "@/redux/features/product-details";
import { AppDispatch, useAppSelector } from "@/redux/store";
import { formatPrice } from "@/utils/formatPrice";
import Image from "next/image";
import { useEffect, useState } from "react";
import toast from "react-hot-toast";
import { useDispatch } from "react-redux";
import ReviewStar from "../Shop/ReviewStar";
import { cartService } from "@/services/cartService";
import { wishlistService } from "@/services/wishlistService";
import { reviewService } from "@/services/reviewService";
import { setWishlistItems } from "@/redux/features/wishlist-slice";
import { fetchCart } from "@/redux/features/cart-slice";
import { ProductVariant } from "@/types/product";

const QuickViewModal = () => {
  const { isModalOpen, closeModal } = useModalContext();
  const { openPreviewModal } = usePreviewSlider();
  const [quantity, setQuantity] = useState(1);
  const dispatch = useDispatch<AppDispatch>();
  const [avgRating, setAvgRating] = useState(0);
  const [totalRating, setTotalRating] = useState(0);
  const [loading, setLoading] = useState<boolean>(true);

  const product = useAppSelector((state) => state.quickViewReducer.value);
  const [activePreview, setActivePreview] = useState(0);

  const defaultVariant = product?.variants?.find((v) => v.is_default);

  const handlePreviewSlider = () => {
    dispatch(updateProductDetails({ ...product }));
    openPreviewModal();
  };

  const handleAddToCart = async () => {
    if (product.stock_quantity > 0) {
      try {
        await cartService.addItem(
          product.id,
          quantity,
          defaultVariant?.color || "",
          defaultVariant?.size || ""
        );
        await dispatch(fetchCart());
        toast.success("Product added to cart!");
        closeModal();
      } catch (error) {
        console.error("Error adding to cart:", error);
        toast.error("Failed to add to cart");
      }
    } else {
      toast.error("This product is out of stock!");
    }
  };

  const handleAddToWishlist = async () => {
    try {
      const data = await wishlistService.toggleItem(product.id);
      dispatch(setWishlistItems(data.items || []));
      toast.success("Product added to wishlist!");
    } catch (error) {
      console.error("Error adding to wishlist:", error);
      toast.error("Failed to add to wishlist");
    }
  };

  const isAlreadyInWishlist = useAppSelector((state) =>
    state.wishlistReducer.items?.some((item) => item.product_id === product.id)
  );

  useEffect(() => {
    function handleClickOutside(event: any) {
      if (!event.target.closest(".modal-content")) {
        closeModal();
      }
    }
    if (isModalOpen) {
      document.addEventListener("mousedown", handleClickOutside);
    }
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      setQuantity(1);
    };
  }, [isModalOpen, closeModal]);

  useEffect(() => {
    if (product?.slug) {
      reviewService.getByProductSlug(product.slug)
        .then((data) => {
          setTotalRating(data?.reviews?.length || 0);
          setAvgRating(
            data?.reviews?.length > 0
              ? data.reviews.reduce((acc: number, review: any) => acc + review.ratings, 0) /
                  data.reviews.length
              : 0
          );
          setLoading(false);
        })
        .catch((error) => {
          console.error("Error fetching reviews:", error);
          setLoading(false);
        });
    }
  }, [product?.slug]);

  return (
    <>
      {product?.title && (
        <div
          className={`${
            isModalOpen ? "z-99999" : "hidden"
          } fixed top-0 left-0 o overflow-y-scroll no-scrollbar max-h-[100vh] w-full sm:py-20 xl:py-25 2xl:py-[230px] bg-dark/70 sm:px-8 px-4 py-5`}
        >
          <div className="flex items-center justify-center ">
            <div className="w-full max-w-[1100px] rounded-xl shadow-3 bg-white p-7.5 relative modal-content">
              <button
                onClick={() => closeModal()}
                className="absolute top-0 right-0 flex items-center justify-center duration-150 ease-in rounded-full sm:top-6 sm:right-6 text-body hover:text-dark"
              >
                <span className="sr-only">Close modal</span>
                <CloseLine />
              </button>

              <div className="flex flex-wrap items-center gap-12.5">
                <div className="max-w-[526px] w-full">
                  <div className="flex gap-5">
                    <div className="flex flex-col gap-5">
                      {product?.variants?.map((thumb: ProductVariant, key: number) => (
                        <button
                          onClick={() => setActivePreview(key)}
                          key={key}
                          className={`flex items-center justify-center w-20 h-20 overflow-hidden rounded-lg bg-gray-1 ease-out duration-200 hover:border-2 hover:border-blue ${
                            activePreview === key && "border-2 border-blue"
                          }`}
                        >
                          <Image
                            src={thumb.image}
                            alt="thumbnail"
                            width={61}
                            height={61}
                            className="aspect-square"
                          />
                        </button>
                      ))}
                    </div>

                    <div className="relative z-1 overflow-hidden flex items-center justify-center w-full sm:min-h-[508px] bg-gray-1 rounded-lg border border-gray-3">
                      <div>
                        <button
                          onClick={handlePreviewSlider}
                          className="absolute z-50 flex items-center justify-center w-10 h-10 duration-200 ease-out bg-white rounded-lg gallery__Image shadow-1 text-dark hover:text-blue top-4 lg:top-8 right-4 lg:right-8"
                        >
                          <span className="sr-only">Fullscreen</span>
                          <FullScreenIcon />
                        </button>

                        <Image
                          src={product?.variants?.[activePreview]?.image || ""}
                          alt="products-details"
                          width={400}
                          height={400}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                <div className="max-w-[445px] w-full">
                  {product.discounted_price &&
                    Number(product.discounted_price) < Number(product.price) && (
                      <span className="inline-block text-custom-xs uppercase rounded-full font-medium text-white py-1 px-3 bg-green mb-6.5">
                        sale{" "}
                        {Math.round(
                          ((Number(product.price) - Number(product.discounted_price)) /
                            Number(product.price)) *
                            100
                        )}
                        % OFF
                      </span>
                    )}

                  <h3 className="mb-4 text-xl font-semibold xl:text-heading-5 text-dark">
                    {product.title}
                  </h3>

                  <div className="flex flex-wrap items-center gap-5 mb-6">
                    {loading ? (
                      <p>Loading...</p>
                    ) : (
                      <div className="flex items-center gap-1.5">
                        <ReviewStar avgRating={avgRating} />
                        <span>
                          <span className="text-dark-2">( {totalRating} reviews )</span>
                        </span>
                      </div>
                    )}

                    <div className="flex items-center gap-2">
                      {product.stock_quantity > 0 ? (
                        <>
                          <CircleCheckIcon className="fill-green" />
                          <span className="text-dark"> In Stock </span>
                        </>
                      ) : (
                        <>
                          <CircleCheckIcon className="fill-red" />
                          <span className="text-body"> Out Of Stock </span>
                        </>
                      )}
                    </div>
                  </div>

                  <p className="text-base line-clamp-3 text-dark-3">
                    {product?.short_description}
                  </p>

                  <div className="flex flex-wrap justify-between gap-5 mt-6 mb-7.5">
                    <div>
                      <h4 className="font-medium text-base text-dark-2 mb-3.5">Price</h4>
                      <span className="flex items-center gap-2">
                        <span
                          className={`text-lg font-medium text-dark-4 xl:text-2xl ${
                            product.discounted_price ? "line-through" : ""
                          }`}
                        >
                          {formatPrice(Number(product.price))}
                        </span>
                        {product.discounted_price && (
                          <span className="text-xl font-semibold text-dark xl:text-heading-4">
                            {formatPrice(Number(product.discounted_price))}
                          </span>
                        )}
                      </span>
                    </div>

                    <div>
                      <h4 className="font-medium text-base text-dark-3 mb-3.5">Quantity</h4>
                      <div className="flex items-center gap-3">
                        <button
                          onClick={() => setQuantity(quantity + 1)}
                          className="flex items-center justify-center w-10 h-10 duration-200 ease-out rounded-lg bg-gray-2 text-dark hover:text-blue"
                        >
                          <span className="sr-only">Increase quantity</span>
                          <PlusIcon />
                        </button>
                        <span className="flex items-center justify-center w-20 h-10 font-medium bg-white border rounded-lg border-gray-4 text-dark">
                          {quantity}
                        </span>
                        <button
                          onClick={() => quantity > 1 && setQuantity(quantity - 1)}
                          className="flex items-center justify-center w-10 h-10 duration-200 ease-out rounded-lg bg-gray-2 text-dark hover:text-blue"
                          disabled={quantity <= 1}
                        >
                          <span className="sr-only">Decrease quantity</span>
                          <MinusIcon />
                        </button>
                      </div>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-4">
                    <button
                      disabled={quantity < 1 || product.stock_quantity < 1}
                      onClick={() => handleAddToCart()}
                      className="inline-flex py-3 font-medium text-white duration-200 ease-out rounded-lg bg-blue px-7 hover:bg-blue-dark"
                    >
                      {product.stock_quantity > 0 ? "Add to Cart" : "Out of Stock"}
                    </button>

                    <button
                      disabled={isAlreadyInWishlist}
                      onClick={() => handleAddToWishlist()}
                      className="inline-flex items-center gap-2 px-6 py-3 font-medium text-white duration-200 ease-out rounded-lg bg-dark hover:bg-opacity-95"
                    >
                      <HeartIcon />
                      {isAlreadyInWishlist ? "Added to Wishlist" : "Add to Wishlist"}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default QuickViewModal;
