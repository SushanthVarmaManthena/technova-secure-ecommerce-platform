import Link from "next/link";

export const metadata = {
  title: "Error - Page Not Found - Technova Electronics",
};

export default function ErrorPage() {
  return (
    <section className="py-20">
      <div className="container">
        <div className="text-center">
          <h1 className="font-bold text-8xl text-dark mb-4">404</h1>
          <h2 className="font-bold text-2xl text-dark mb-4">Page Not Found</h2>
          <p className="text-dark-4 mb-8">Oops! The page you are looking for doesn't exist.</p>
          <Link
            href="/"
            className="inline-block px-8 py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors"
          >
            Go Back Home
          </Link>
        </div>
      </div>
    </section>
  );
}
