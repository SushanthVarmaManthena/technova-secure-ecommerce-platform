"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authService } from "@/services/authService";
import toast from "react-hot-toast";

export default function ForgotPasswordPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [emailSent, setEmailSent] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!email) {
      toast.error("Please enter your email address");
      return;
    }

    setLoading(true);

    try {
      await authService.requestPasswordReset(email);
      setEmailSent(true);
      toast.success("If the email exists, a password reset link has been sent");
    } catch (error: any) {
      console.error("Password reset error:", error);
      toast.error("Failed to send reset email. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  if (emailSent) {
    return (
      <section className="py-20">
        <div className="container">
          <div className="max-w-md mx-auto">
            <div className="bg-white rounded-xl border border-gray-3 p-8 text-center">
              <div className="w-16 h-16 bg-green-light rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
              <h2 className="font-bold text-2xl text-dark text-center mb-4">Check Your Email</h2>
              <p className="text-gray-5 mb-6">
                We have sent password reset instructions to <span className="font-medium text-dark">{email}</span>
              </p>
              <p className="text-sm text-gray-5 mb-6">
                If you don&apos;t see the email, check your spam folder.
              </p>
              <Link href="/signin" className="text-blue hover:underline">
                Back to Sign In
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
          <div className="bg-white rounded-xl border border-gray-3 p-8">
            <h2 className="font-bold text-2xl text-dark text-center mb-2">Forgot Password</h2>
            <p className="text-gray-5 text-center mb-6">
              Enter your email and we&apos;ll send you instructions to reset your password
            </p>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Email</label>
                <input
                  type="email"
                  name="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  placeholder="Enter your email"
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-2 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
              >
                {loading ? "Sending..." : "Send Reset Link"}
              </button>
            </form>

            <div className="mt-6 text-center">
              <span className="text-sm text-gray-5">Remember your password? </span>
              <Link href="/signin" className="text-sm text-blue hover:underline">
                Sign In
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}