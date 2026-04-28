import Link from "next/link";
import React from "react";
import Image from "next/image";
import { Category } from "@/types/category";

const SingleItem = ({ item }: { item: Category }) => {
  // Fallback to id if slug is undefined
  const categorySlug = item.slug || item.id || "unknown-category";
  // console.log("Rendering category item:", { item});
  
  return (
    <Link
      href={`/products?category=${categorySlug}`}
      className="flex flex-col items-center group"
    >
      <div className="w-[130px] h-[130px] bg-[#F2F3F8]  rounded-full flex items-center justify-center mb-4">
        {item.image && (
          <Image src={item.image} alt="Category" width={80} height={80} />
        )}
      </div>

      <div className="flex justify-center">
        <h3 className="inline-block text-base font-medium text-center duration-500 text-dark group-hover:text-blue">
          {item.name}
        </h3>
      </div>
    </Link>
  );
};

export default SingleItem;

