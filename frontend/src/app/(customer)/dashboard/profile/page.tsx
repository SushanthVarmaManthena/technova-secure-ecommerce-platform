"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/app/context/AuthContext";
import Image from "next/image";
import apiClient from "@/lib/api-client";

interface ExtendedProfile {
  bio: string;
  website: string;
  location: string;
  date_of_birth: string;
}

export default function ProfilePage() {
  const { user, loading: authLoading, isCustomer } = useAuth();
  const [loading, setLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  const [pwForm, setPwForm] = useState({
    current_password: "",
    new_password: "",
    confirm_password: "",
  });
  const [pwLoading, setPwLoading] = useState(false);
  const [pwSuccess, setPwSuccess] = useState("");
  const [pwError, setPwError] = useState("");

  const [formData, setFormData] = useState({
    first_name: "",
    last_name: "",
    email: "",
    phone_number: "",
  });

  const [profileData, setProfileData] = useState<ExtendedProfile>({
    bio: "",
    website: "",
    location: "",
    date_of_birth: "",
  });

  useEffect(() => {
    if (!authLoading && !isCustomer) {
      window.location.href = "/signin";
    }
  }, [authLoading, isCustomer]);

  useEffect(() => {
    if (user) {
      setFormData({
        first_name: user.first_name || "",
        last_name: user.last_name || "",
        email: user.email || "",
        phone_number: user.phone_number || "",
      });
      apiClient
        .get("/accounts/profile/")
        .then((res) => {
          setProfileData({
            bio: res.data.bio || "",
            website: res.data.website || "",
            location: res.data.location || "",
            date_of_birth: res.data.date_of_birth || "",
          });
        })
        .catch(() => {});
    }
  }, [user]);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleProfileChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => {
    setProfileData({ ...profileData, [e.target.name]: e.target.value });
  };

  const handlePwChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setPwForm({ ...pwForm, [e.target.name]: e.target.value });
  };

  const handlePasswordSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwError("");
    if (pwForm.new_password !== pwForm.confirm_password) {
      setPwError("New passwords do not match.");
      return;
    }
    setPwLoading(true);
    try {
      await apiClient.post("/accounts/change-password/", {
        current_password: pwForm.current_password,
        new_password: pwForm.new_password,
      });
      setPwSuccess("Password updated successfully!");
      setPwForm({ current_password: "", new_password: "", confirm_password: "" });
      setTimeout(() => setPwSuccess(""), 3000);
    } catch (err: any) {
      const detail =
        err?.response?.data?.error?.message ??
        err?.response?.data?.error ??
        "Failed to update password.";
      setPwError(detail);
    } finally {
      setPwLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErrorMessage("");
    try {
      await apiClient.patch("/accounts/me/", {
        first_name: formData.first_name,
        last_name: formData.last_name,
        phone_number: formData.phone_number,
      });
      await apiClient.patch("/accounts/profile/", {
        bio: profileData.bio,
        website: profileData.website,
        location: profileData.location,
        date_of_birth: profileData.date_of_birth || null,
      });
      setSuccessMessage("Profile updated successfully!");
      setTimeout(() => setSuccessMessage(""), 3000);
    } catch (error: any) {
      setErrorMessage(
        error?.response?.data?.detail ?? "Failed to update profile."
      );
    } finally {
      setLoading(false);
    }
  };

  if (authLoading) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="flex items-center justify-center min-h-[400px]">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="pb-20">
      <div className="container">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-dark mb-2">My Profile</h1>
            <p className="text-dark-4">Manage your personal information</p>
          </div>
          <Link
            href="/dashboard"
            className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
          >
            Back to Dashboard
          </Link>
        </div>

        {successMessage && (
          <div className="mb-6 p-4 bg-green-100 text-green-800 rounded-lg">
            {successMessage}
          </div>
        )}
        {errorMessage && (
          <div className="mb-6 p-4 bg-red-100 text-red-800 rounded-lg">
            {errorMessage}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Avatar card */}
          <div className="bg-white rounded-xl border border-gray-3 p-6">
            <div className="text-center">
              <div className="w-32 h-32 mx-auto mb-4 relative rounded-full overflow-hidden bg-gray-2">
                {user?.image ? (
                  <Image
                    src={user.image}
                    alt={user.first_name || "Profile"}
                    fill
                    className="object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-4xl text-gray-4">
                    {user?.first_name?.charAt(0) || "U"}
                  </div>
                )}
              </div>
              <h2 className="text-xl font-semibold text-dark">
                {user?.first_name} {user?.last_name}
              </h2>
              <p className="text-dark-4">{user?.email}</p>
              <button
                type="button"
                className="mt-4 px-4 py-2 text-sm text-blue hover:text-blue-dark transition-colors"
              >
                Change Photo
              </button>
            </div>
            <div className="mt-6 pt-6 border-t border-gray-3 space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-dark-4">Account Status</span>
                <span className="text-green font-medium">Active</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-dark-4">Email Verified</span>
                <span
                  className={
                    user?.is_verified
                      ? "text-green font-medium"
                      : "text-yellow font-medium"
                  }
                >
                  {user?.is_verified ? "Verified" : "Pending"}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-dark-4">Member Since</span>
                <span className="text-dark">
                  {user?.date_joined
                    ? new Date(user.date_joined).toLocaleDateString()
                    : "N/A"}
                </span>
              </div>
            </div>
          </div>

          {/* Forms */}
          <div className="lg:col-span-2 space-y-6">
            <form
              onSubmit={handleSubmit}
              className="bg-white rounded-xl border border-gray-3 p-6"
            >
              <h2 className="text-xl font-semibold text-dark mb-6">
                Personal Information
              </h2>
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">
                      First Name
                    </label>
                    <input
                      type="text"
                      name="first_name"
                      value={formData.first_name}
                      onChange={handleChange}
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">
                      Last Name
                    </label>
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
                  <label className="block text-sm font-medium text-dark mb-1">
                    Email Address
                  </label>
                  <input
                    type="email"
                    name="email"
                    value={formData.email}
                    disabled
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg bg-gray-50 text-gray-4 cursor-not-allowed"
                  />
                  <p className="text-xs text-dark-4 mt-1">
                    Contact support to change your email
                  </p>
                </div>

                <div>
                  <label className="block text-sm font-medium text-dark mb-1">
                    Phone Number
                  </label>
                  <input
                    type="tel"
                    name="phone_number"
                    value={formData.phone_number}
                    onChange={handleChange}
                    placeholder="Enter your phone number"
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-dark mb-1">
                    Bio
                  </label>
                  <textarea
                    name="bio"
                    value={profileData.bio}
                    onChange={handleProfileChange}
                    rows={3}
                    placeholder="Tell us a little about yourself"
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue resize-none"
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">
                      Location
                    </label>
                    <input
                      type="text"
                      name="location"
                      value={profileData.location}
                      onChange={handleProfileChange}
                      placeholder="City, Country"
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">
                      Website
                    </label>
                    <input
                      type="url"
                      name="website"
                      value={profileData.website}
                      onChange={handleProfileChange}
                      placeholder="https://yoursite.com"
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-dark mb-1">
                    Date of Birth
                  </label>
                  <input
                    type="date"
                    name="date_of_birth"
                    value={profileData.date_of_birth}
                    onChange={handleProfileChange}
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>
              </div>

              <div className="mt-6 pt-6 border-t border-gray-3 flex justify-end">
                <button
                  type="submit"
                  disabled={loading}
                  className="px-6 py-3 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
                >
                  {loading ? "Saving..." : "Save Changes"}
                </button>
              </div>
            </form>

            {/* Password Section */}
            <div className="bg-white rounded-xl border border-gray-3 p-6">
              <h2 className="text-xl font-semibold text-dark mb-6">
                Change Password
              </h2>
              {pwSuccess && (
                <div className="mb-4 p-3 bg-green-100 text-green-800 rounded-lg text-sm">
                  {pwSuccess}
                </div>
              )}
              {pwError && (
                <div className="mb-4 p-3 bg-red-100 text-red-800 rounded-lg text-sm">
                  {pwError}
                </div>
              )}
              <form onSubmit={handlePasswordSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">
                    Current Password
                  </label>
                  <input
                    type="password"
                    name="current_password"
                    value={pwForm.current_password}
                    onChange={handlePwChange}
                    required
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">
                    New Password
                  </label>
                  <input
                    type="password"
                    name="new_password"
                    value={pwForm.new_password}
                    onChange={handlePwChange}
                    required
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">
                    Confirm New Password
                  </label>
                  <input
                    type="password"
                    name="confirm_password"
                    value={pwForm.confirm_password}
                    onChange={handlePwChange}
                    required
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>
                <div className="mt-6">
                  <button
                    type="submit"
                    disabled={pwLoading}
                    className="px-6 py-3 border border-gray-3 text-dark rounded-lg hover:border-blue hover:text-blue transition-colors disabled:opacity-50"
                  >
                    {pwLoading ? "Updating..." : "Update Password"}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
