import { getBlogBySlug, getRecentBlogs, getBlogCategories } from "@/get-api-data/blog";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Blog, BlogCategory } from "@/types/blog";
import { calculateReadingTime, formatReadingTime, getAuthorDisplayName, getAuthorAvatar } from "@/utils/blogUtils";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const blog = await getBlogBySlug(slug);

  if (!blog) return { title: "Blog Not Found" };

  return {
    title: `${blog.title} - Technova Electronics`,
    description: blog.meta_description || "Blog post",
  };
}

export default async function BlogDetailsWithSidebarPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const blog = await getBlogBySlug(slug);

  if (!blog) {
    notFound();
  }

  const readingTime = calculateReadingTime(blog.content);

  const [recentBlogs, categories] = await Promise.all([
    getRecentBlogs(3),
    getBlogCategories()
  ]);

  return (
    <section className="pb-20">
      <div className="container">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <article className="bg-white rounded-xl border border-gray-3 overflow-hidden">
              <div className="relative h-80 bg-[#F6F7FB]">
                <Image
                  src={blog.mainImage || "/images/blog/placeholder.jpg"}
                  alt={blog.title}
                  fill
                  className="object-cover"
                />
              </div>

              <div className="p-8">
                <div className="flex items-center gap-4 text-sm text-dark-4 mb-4">
                  <span className="px-3 py-1 bg-blue/10 text-blue rounded-full">
                    {blog.category?.name || "Uncategorized"}
                  </span>
                  <span>{new Date(blog.created_at).toLocaleDateString()}</span>
                  <span>•</span>
                  <span>{formatReadingTime(readingTime)}</span>
                  {blog.author && (
                    <>
                      <span>•</span>
                      <div className="flex items-center gap-2">
                        <Image
                          src={getAuthorAvatar(blog.author)}
                          alt={getAuthorDisplayName(blog.author)}
                          width={24}
                          height={24}
                          className="rounded-full"
                        />
                        <span>By {getAuthorDisplayName(blog.author)}</span>
                      </div>
                    </>
                  )}
                </div>

                <h1 className="font-bold text-3xl text-dark mb-6">{blog.title}</h1>

                <div
                  className="prose prose-lg max-w-none text-dark-4"
                  dangerouslySetInnerHTML={{ __html: blog.content || "" }}
                />

                {blog.tags && blog.tags.length > 0 && (
                  <div className="mt-8 pt-8 border-t border-gray-3">
                    <h4 className="font-medium text-dark mb-3">Tags</h4>
                    <div className="flex flex-wrap gap-2">
                      {blog.tags.map((tag: string, index: number) => (
                        <Link
                          key={index}
                          href={`/blogs/blog-grid?tag=${encodeURIComponent(tag)}`}
                          className="px-3 py-1 bg-gray-100 text-dark-4 text-sm rounded-full hover:bg-blue/10 hover:text-blue transition-colors"
                        >
                          #{tag}
                        </Link>
                      ))}
                    </div>
                  </div>
                )}

                {/* Social Share Buttons */}
                <div className="mt-8 pt-8 border-t border-gray-3">
                  <h4 className="font-medium text-dark mb-3">Share this post</h4>
                  <div className="flex gap-3">
                    <a
                      href={`https://twitter.com/intent/tweet?text=${encodeURIComponent(blog.title)}&url=${encodeURIComponent(typeof window !== 'undefined' ? window.location.href : '')}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-2 px-4 py-2 bg-blue text-white text-sm rounded-lg hover:bg-blue-dark transition-colors"
                    >
                      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                        <path d="M23.953 4.57a10 10 0 01-2.825.775 4.958 4.958 0 002.163-2.723c-.951.555-2.005.959-3.127 1.184a4.92 4.92 0 00-8.384 4.482C7.69 8.095 4.067 6.13 1.64 3.162a4.822 4.822 0 00-.666 2.475c0 1.71.87 3.213 2.188 4.096a4.904 4.904 0 01-2.228-.616v.06a4.923 4.923 0 003.946 4.827 4.996 4.996 0 01-2.212.085 4.936 4.936 0 004.604 3.417 9.867 9.867 0 01-6.102 2.105c-.39 0-.779-.023-1.17-.067a13.995 13.995 0 007.557 2.209c9.053 0 13.998-7.496 13.998-13.985 0-.21 0-.42-.015-.63A9.935 9.935 0 0024 4.59z"/>
                      </svg>
                      Twitter
                    </a>
                    <a
                      href={`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(typeof window !== 'undefined' ? window.location.href : '')}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 transition-colors"
                    >
                      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                        <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/>
                      </svg>
                      Facebook
                    </a>
                    <a
                      href={`https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(typeof window !== 'undefined' ? window.location.href : '')}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-2 px-4 py-2 bg-blue-700 text-white text-sm rounded-lg hover:bg-blue-800 transition-colors"
                    >
                      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                        <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
                      </svg>
                      LinkedIn
                    </a>
                  </div>
                </div>
              </div>
            </article>

            <div className="mt-8">
              <Link
                href="/blogs/blog-grid-with-sidebar"
                className="inline-flex items-center gap-2 text-blue hover:underline"
              >
                ← Back to Blog
              </Link>
            </div>
          </div>

          <div>
            <div className="bg-white rounded-xl border border-gray-3 p-6 mb-6 sticky top-24">
              <h3 className="font-semibold text-lg text-dark mb-4">Recent Posts</h3>
              <div className="space-y-4">
                {recentBlogs.map((recent: Blog) => (
                  <div key={recent.id} className="flex gap-3">
                    <div className="w-16 h-16 relative bg-[#F6F7FB] rounded-lg overflow-hidden flex-shrink-0">
                      <Image
                        src={recent.mainImage || "/images/blog/placeholder.jpg"}
                        alt={recent.title}
                        fill
                        className="object-cover"
                      />
                    </div>
                    <div>
                      <Link
                        href={`/blogs/blog-details-with-sidebar/${recent.slug}`}
                        className="font-medium text-dark text-sm hover:text-blue line-clamp-2"
                      >
                        {recent.title}
                      </Link>
                      <p className="text-dark-4 text-xs mt-1">
                        {new Date(recent.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white rounded-xl border border-gray-3 p-6">
              <h3 className="font-semibold text-lg text-dark mb-4">Categories</h3>
              <ul className="space-y-2">
                {categories.map((cat: BlogCategory) => (
                  <li key={cat.id}>
                    <Link
                      href={`/blogs/blog-grid-with-sidebar?category=${cat.slug}`}
                      className="text-dark-4 hover:text-blue transition-colors"
                    >
                      {cat.name}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
