"use client";

import { useState, Suspense } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useSearchParams } from "next/navigation";
import { authService } from "@/services/authService";
import toast from "react-hot-toast";

function VerifyEmailForm() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const token = searchParams.get("token");
  
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleVerify = async () => {
    if (!token) {
      setError("Invalid verification token");
      return;
    }

    setLoading(true);
    setError("");

    try {
      await authService.verifyEmail(token);
      toast.success("Email verified successfully!");
      // Redirect to signin with next parameter to go to setup-mfa after login
      router.push("/signin?next=/setup-mfa%3Fmandatory%3Dtrue");
    } catch (err: any) {
      console.error("Verification error:", err);
      const message = err.response?.data?.error?.message || "Invalid or expired verification token";
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  if (!token) {
    return (
      <section className="py-20">
        <div className="container">
          <div className="max-w-md mx-auto">
            <div className="bg-white rounded-xl border border-gray-3 p-8 text-center">
              <div className="w-16 h-16 bg-red-light rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-red" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </div>
              <h2 className="font-bold text-2xl text-dark text-center mb-4">Invalid Link</h2>
              <p className="text-gray-5 mb-6">
                This email verification link is invalid or has expired.
              </p>
              <Link href="/signup" className="text-blue hover:underline">
                Create a new account
              </Link>
            </div>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="py-20">
      <div className="container">
        <div className="max-w-md mx-auto">
          <div className="bg-white rounded-xl border border-gray-3 p-8 text-center">
            <h2 className="font-bold text-2xl text-dark text-center mb-2">Verify Your Email</h2>
            <p className="text-gray-5 text-center mb-6">
              Click the button below to verify your email address.
            </p>

            {error && (
              <div className="bg-red-light border border-red text-red px-4 py-3 rounded-lg mb-4">
                {error}
              </div>
            )}

            <button
              onClick={handleVerify}
              disabled={loading}
              className="w-full py-2 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
            >
              {loading ? "Verifying..." : "Verify Email"}
            </button>

            <div className="mt-6 text-center">
              <Link href="/signup" className="text-sm text-blue hover:underline">
                Need a new verification link? Sign up
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function VerifyEmailPage() {
  return (
    <Suspense fallback={
      <section className="py-20">
        <div className="container">
          <div className="max-w-md mx-auto">
            <div className="bg-white rounded-xl border border-gray-3 p-8 text-center">
              <p className="text-gray-5">Loading...</p>
            </div>
          </div>
        </div>
      </section>
    }>
      <VerifyEmailForm />
    </Suspense>
  );
}