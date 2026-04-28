"use client";

import { useState, Suspense } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { authService } from "@/services/authService";
import toast from "react-hot-toast";

function ResetPasswordForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const token = searchParams.get("token");
  
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!token) {
      toast.error("Invalid reset token");
      return;
    }

    if (!password) {
      toast.error("Please enter a new password");
      return;
    }

    if (password.length < 8) {
      toast.error("Password must be at least 8 characters");
      return;
    }

    if (password !== confirmPassword) {
      toast.error("Passwords do not match");
      return;
    }

    setLoading(true);

    try {
      await authService.resetPassword(token, password);
      setSuccess(true);
      toast.success("Password reset successfully!");
    } catch (error: any) {
      console.error("Password reset error:", error);
      const message = error.response?.data?.error?.message || "Failed to reset password. The token may be invalid or expired.";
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
                This password reset link is invalid or has expired.
              </p>
              <Link href="/forgot-password" className="text-blue hover:underline">
                Request a new reset link
              </Link>
            </div>
          </div>
        </div>
      </section>
    );
  }

  if (success) {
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
              <h2 className="font-bold text-2xl text-dark text-center mb-4">Password Reset</h2>
              <p className="text-gray-5 mb-6">
                Your password has been reset successfully.
              </p>
              <Link href="/signin" className="inline-block px-6 py-2 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors">
                Sign In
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
            <h2 className="font-bold text-2xl text-dark text-center mb-2">Reset Password</h2>
            <p className="text-gray-5 text-center mb-6">
              Enter your new password below
            </p>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-dark mb-1">New Password</label>
                <input
                  type="password"
                  name="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  minLength={8}
                  placeholder="Enter new password"
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-dark mb-1">Confirm Password</label>
                <input
                  type="password"
                  name="confirmPassword"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                  minLength={8}
                  placeholder="Confirm new password"
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-2 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
              >
                {loading ? "Resetting..." : "Reset Password"}
              </button>
            </form>

            <div className="mt-6 text-center">
              <Link href="/signin" className="text-sm text-blue hover:underline">
                Back to Sign In
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function ResetPasswordPage() {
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
      <ResetPasswordForm />
    </Suspense>
  );
}