import { redirect } from "next/navigation";

type PageProps = {
  params: {
    slug: string;
  };
};

export default function CategoryRedirectPage({ params }: PageProps) {
  redirect(`/products?category=${encodeURIComponent(params.slug)}`);
}
