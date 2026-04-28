"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import apiClient from "@/lib/api-client";
import toast from "react-hot-toast";

export default function SignUpPage() {
  const router = useRouter();
  const [formData, setFormData] = useState({
    first_name: "",
    last_name: "",
    email: "",
    password: "",
    confirm_password: "",
  });
  const [loading, setLoading] = useState(false);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (formData.password !== formData.confirm_password) {
      toast.error("Passwords do not match");
      return;
    }

    setLoading(true);

    try {
      await apiClient.post("/auth/register/", {
        first_name: formData.first_name,
        last_name: formData.last_name,
        email: formData.email,
        password: formData.password,
      });

      toast.success("Account created successfully! Please sign in.");
      router.push("/signin");
    } catch (error: any) {
      console.error("Signup error:", error);
      const message = error.response?.data?.email?.[0] || error.response?.data?.detail || "Failed to create account";
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="py-20">
      <div className="container">
        <div className="max-w-md mx-auto">
          <div className="bg-white rounded-xl border border-gray-3 p-8">
            <h2 className="font-bold text-2xl text-dark text-center mb-6">Create Account</h2>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">First Name</label>
                  <input
                    type="text"
                    name="first_name"
                    value={formData.first_name}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">Last Name</label>
                  <input
                    type="text"
                    name="last_name"
                    value={formData.last_name}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-dark mb-1">Email</label>
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-dark mb-1">Password</label>
                <input
                  type="password"
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  required
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-dark mb-1">Confirm Password</label>
                <input
                  type="password"
                  name="confirm_password"
                  value={formData.confirm_password}
                  onChange={handleChange}
                  required
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>

              <label className="flex items-start gap-2">
                <input type="checkbox" required className="w-4 h-4 text-blue rounded mt-1" />
                <span className="text-sm text-dark-4">I agree to the <Link href="/terms-conditions" className="text-blue hover:underline">Terms & Conditions</Link> and <Link href="/privacy-policy" className="text-blue hover:underline">Privacy Policy</Link></span>
              </label>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:bg-gray-400"
              >
                {loading ? "Creating Account..." : "Create Account"}
              </button>
            </form>

            {/* <div className="relative my-6">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-gray-3"></div>
              </div>
              <div className="relative flex justify-center text-sm">
                <span className="px-4 bg-white text-dark-4">Or continue with</span>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <button
                className="py-2 px-4 border border-gray-3 rounded-lg font-medium text-dark hover:bg-gray-50 transition-colors"
                onClick={() => toast.error("Social login is currently disabled for this architecture.")}
              >
                GitHub
              </button>
              <button
                className="py-2 px-4 border border-gray-3 rounded-lg font-medium text-dark hover:bg-gray-50 transition-colors"
                onClick={() => toast.error("Social login is currently disabled for this architecture.")}
              >
                Google
              </button>
            </div> */}

            <p className="text-center text-dark-4 mt-6">
              Already have an account?{" "}
              <Link href="/signin" className="text-blue hover:underline">
                Sign in
              </Link>
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
