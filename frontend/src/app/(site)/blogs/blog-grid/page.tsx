import { getBlogs } from "@/get-api-data/blog";
import Image from "next/image";
import Link from "next/link";

import { Blog } from "@/types/blog";

export const metadata = {
  title: "Blog - Technova Electronics",
  description: "Latest news and articles",
};

export default async function BlogGridPage() {
  const blogs = await getBlogs();

  return (
    <section className="pb-20">
      <div className="container">
        <div className="text-center mb-10">
          <h2 className="font-bold text-3xl md:text-4xl text-dark mb-4">Our Blog</h2>
          <p className="text-dark-4 max-w-xl mx-auto">
            Latest news, articles and updates from our team
          </p>
        </div>

        {blogs.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {blogs.map((blog: Blog) => (
              <article key={blog.id} className="bg-white rounded-xl border border-gray-3 overflow-hidden hover:shadow-lg transition-shadow">
                <div className="relative h-48 bg-[#F6F7FB]">
                  <Image
                    src={blog.mainImage || "/images/blog/placeholder.jpg"}
                    alt={blog.title}
                    fill
                    className="object-cover"
                  />
                </div>
                <div className="p-6">
                  <div className="flex items-center gap-2 text-sm text-dark-4 mb-3">
                    <span>{blog.category?.name || "Uncategorized"}</span>
                    <span>•</span>
                    <span>{new Date(blog.created_at).toLocaleDateString()}</span>
                  </div>
                  <h3 className="font-semibold text-lg text-dark mb-2 line-clamp-2">
                    <Link href={`/blogs/blog-details/${blog.slug}`} className="hover:text-blue">
                      {blog.title}
                    </Link>
                  </h3>
                  <p className="text-dark-4 text-sm line-clamp-2 mb-4">
                    {blog.meta_description || "Click to read more..."}
                  </p>
                  <Link
                    href={`/blogs/blog-details/${blog.slug}`}
                    className="text-blue font-medium hover:underline"
                  >
                    Read More →
                  </Link>
                </div>
              </article>
            ))}
          </div>
        ) : (
          <div className="text-center py-20">
            <p className="text-xl text-dark-4">No blog posts found</p>
          </div>
        )}
      </div>
    </section>
  );
}
