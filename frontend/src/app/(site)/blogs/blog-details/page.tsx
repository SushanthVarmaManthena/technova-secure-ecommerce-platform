import { redirect } from "next/navigation";

export default function BlogDetailsRedirectPage() {
  redirect("/blogs/blog-grid");
}
