import Link from "next/link";
import Image from "next/image";
import { formatPrice } from "@/utils/formatPrice";
import { HeroBanner } from "@/types/hero";

export default function HeroBannerItem({ bannerItem }: { bannerItem: HeroBanner }) {
  // Handle missing product data
  const product = bannerItem?.product;
  const hasProduct = product && product.slug;
  const displayPrice = product?.discounted_price || product?.price;

  return (
    <div className="relative w-full px-6 bg-white border rounded-2xl border-gray-2">
      <div className="flex items-center justify-between gap-5">
        <div className="w-1/2">
          <div className="pt-5 mb-10">
            <h2 className="max-w-[153px] font-semibold text-dark text-xl hover:text-blue">
              {hasProduct ? (
                <Link href={`/products/${product.slug}`}>
                  {bannerItem?.title || "Featured Product"}
                </Link>
              ) : (
                <span>{bannerItem?.title || "Featured Product"}</span>
              )}
            </h2>
            {bannerItem?.subtitle && (
              <p className="text-sm text-dark-3">
                {bannerItem.subtitle}
              </p>
            )}
          </div>
          {product && displayPrice && (
            <div className="pb-6">
              <p className="font-medium text-dark-4 text-xs mb-1.5 uppercase">
                limited time offer
              </p>
              <span className="flex items-center gap-2.5">
                <span className="font-bold text-heading-5 text-dark">
                  {formatPrice(Number(displayPrice))}
                </span>
                {product.discounted_price && product.price && (
                  <span className="text-2xl font-medium line-through text-dark-4">
                    {formatPrice(Number(product.price))}
                  </span>
                )}
              </span>
            </div>
          )}
        </div>
        <div className="w-1/2">
          <Image
            src={bannerItem?.image || "/images/placeholder-product.jpg"}
            alt={`${bannerItem?.title || 'Featured product'} - ${bannerItem?.product?.title || 'Product image'}`}
            width={170}
            height={210}
          />
        </div>
      </div>
    </div>
  );
}
