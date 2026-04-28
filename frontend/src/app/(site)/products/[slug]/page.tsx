import { getProductBySlug, getRelatedProducts } from "@/get-api-data/product";
import { notFound } from "next/navigation";
import { Metadata } from "next";
import ProductDetailsClient from "./ProductDetailsClient";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const product = await getProductBySlug(slug);

  if (!product) return { title: "Product Not Found" };

  return {
    title: `${product.title} - Technova Electronics`,
    description: product.short_description,
  };
}

export default async function ProductDetailsPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const product = await getProductBySlug(slug);

  if (!product) {
    notFound();
  }

  const relatedProducts = await getRelatedProducts(
    product.category?.name || "",
    product.id,
    product.title
  );

  return (
    <ProductDetailsClient
      product={product as any}
      relatedProducts={relatedProducts as any}
    />
  );
}
