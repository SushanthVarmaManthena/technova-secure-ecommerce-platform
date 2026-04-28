import Link from "next/link";

export const metadata = {
  title: "Mail Success - Technova Electronics",
};

export default function MailSuccessPage() {
  return (
    <section className="py-20">
      <div className="container">
        <div className="max-w-md mx-auto text-center">
          <div className="w-20 h-20 mx-auto mb-6 rounded-full bg-green-100 flex items-center justify-center">
            <svg className="w-10 h-10 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          
          <h2 className="font-bold text-2xl text-dark mb-4">Message Sent Successfully!</h2>
          <p className="text-dark-4 mb-8">
            Thank you for contacting us. We'll get back to you as soon as possible.
          </p>
          
          <Link
            href="/"
            className="inline-block px-8 py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors"
          >
            Back to Home
          </Link>
        </div>
      </div>
    </section>
  );
}
