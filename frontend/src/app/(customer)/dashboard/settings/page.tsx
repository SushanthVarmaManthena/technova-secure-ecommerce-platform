"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/app/context/AuthContext";
import { authService } from "@/services/authService";
import apiClient from "@/lib/api-client";
import toast from "react-hot-toast";

export default function SettingsPage() {
  const { user, loading: authLoading, isCustomer, refreshUser } = useAuth();
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [mfaLoading, setMfaLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");
  const [showDisableConfirm, setShowDisableConfirm] = useState(false);
  const [disablePassword, setDisablePassword] = useState("");

  const [emailNotifications, setEmailNotifications] = useState(true);
  const [smsNotifications, setSmsNotifications] = useState(false);
  const [newsletter, setNewsletter] = useState(true);

  useEffect(() => {
    if (!authLoading && !isCustomer) {
      window.location.href = "/signin";
    }
  }, [authLoading, isCustomer]);

  // Populate from user object once loaded
  useEffect(() => {
    if (user) {
      setEmailNotifications((user as any).email_notifications ?? true);
      setSmsNotifications((user as any).sms_notifications ?? false);
      setNewsletter((user as any).newsletter ?? true);
    }
  }, [user]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErrorMessage("");
    try {
      await apiClient.patch("/accounts/me/", {
        email_notifications: emailNotifications,
        sms_notifications: smsNotifications,
        newsletter,
      });
      setSuccessMessage("Settings saved successfully!");
      setTimeout(() => setSuccessMessage(""), 3000);
    } catch (error: any) {
      setErrorMessage(error?.response?.data?.detail ?? "Failed to save settings.");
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
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-dark mb-2">Account Settings</h1>
            <p className="text-dark-4">Manage your account preferences</p>
          </div>
          <Link
            href="/dashboard"
            className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
          >
            ← Back to Dashboard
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

        <form onSubmit={handleSubmit}>
          {/* Notification Settings */}
          <div className="bg-white rounded-xl border border-gray-3 p-6 mb-6">
            <h2 className="text-xl font-semibold text-dark mb-4">Notification Preferences</h2>
            
            <div className="space-y-4">
              <label className="flex items-center justify-between cursor-pointer">
                <div>
                  <p className="font-medium text-dark">Email Notifications</p>
                  <p className="text-sm text-dark-4">Receive order updates via email</p>
                </div>
                <div className="relative">
                  <input
                    type="checkbox"
                    checked={emailNotifications}
                    onChange={(e) => setEmailNotifications(e.target.checked)}
                    className="sr-only peer"
                  />
                  <div className="w-11 h-6 bg-gray-3 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-3 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue"></div>
                </div>
              </label>

              <label className="flex items-center justify-between cursor-pointer">
                <div>
                  <p className="font-medium text-dark">SMS Notifications</p>
                  <p className="text-sm text-dark-4">Receive order updates via SMS</p>
                </div>
                <div className="relative">
                  <input
                    type="checkbox"
                    checked={smsNotifications}
                    onChange={(e) => setSmsNotifications(e.target.checked)}
                    className="sr-only peer"
                  />
                  <div className="w-11 h-6 bg-gray-3 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-3 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue"></div>
                </div>
              </label>

              <label className="flex items-center justify-between cursor-pointer">
                <div>
                  <p className="font-medium text-dark">Newsletter</p>
                  <p className="text-sm text-dark-4">Receive promotional emails and deals</p>
                </div>
                <div className="relative">
                  <input
                    type="checkbox"
                    checked={newsletter}
                    onChange={(e) => setNewsletter(e.target.checked)}
                    className="sr-only peer"
                  />
                  <div className="w-11 h-6 bg-gray-3 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-3 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue"></div>
                </div>
              </label>
            </div>
          </div>

          {/* Privacy Settings */}
          <div className="bg-white rounded-xl border border-gray-3 p-6 mb-6">
            <h2 className="text-xl font-semibold text-dark mb-4">Privacy</h2>
            
            <div className="space-y-4">
              <div className="flex items-center justify-between py-3 border-b border-gray-3">
                <div>
                  <p className="font-medium text-dark">Profile Visibility</p>
                  <p className="text-sm text-dark-4">Allow others to see your profile</p>
                </div>
                <button
                  type="button"
                  className="px-4 py-2 text-sm text-red hover:text-red-dark transition-colors"
                >
                  Make Private
                </button>
              </div>
              
              <div className="flex items-center justify-between py-3">
                <div>
                  <p className="font-medium text-dark">Delete Account</p>
                  <p className="text-sm text-dark-4">Permanently delete your account and data</p>
                </div>
                <button
                  type="button"
                  className="px-4 py-2 text-sm bg-red text-white rounded-lg hover:bg-red-dark transition-colors"
                >
                  Delete Account
                </button>
              </div>
            </div>
          </div>

          {/* MFA Settings */}
          <div className="bg-white rounded-xl border border-gray-3 p-6 mb-6">
            <h2 className="text-xl font-semibold text-dark mb-4">Two-Factor Authentication</h2>
            
            <div className="flex items-center justify-between py-3">
              <div>
                <p className="font-medium text-dark">Authenticator App</p>
                <p className="text-sm text-dark-4">
                  {user?.mfa_enabled 
                    ? "Your account is protected with 2FA" 
                    : "Add an extra layer of security to your account"}
                </p>
              </div>
              {user?.mfa_enabled ? (
                <div className="flex items-center gap-3">
                  <span className="px-3 py-1 bg-green-100 text-green-800 text-sm rounded-full">
                    Enabled
                  </span>
                  <button
                    type="button"
                    onClick={() => setShowDisableConfirm(true)}
                    className="px-4 py-2 text-sm text-red hover:text-red-dark transition-colors"
                  >
                    Disable
                  </button>
                </div>
              ) : (
                <button
                  type="button"
                  onClick={() => router.push("/setup-mfa")}
                  className="px-4 py-2 text-sm bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors"
                >
                  Enable 2FA
                </button>
              )}
            </div>

            {showDisableConfirm && (
              <div className="mt-4 p-4 bg-red-50 border border-red rounded-lg">
                <p className="text-sm text-red-800 mb-3">
                  Enter your password to disable two-factor authentication.
                </p>
                <div className="flex gap-2">
                  <input
                    type="password"
                    value={disablePassword}
                    onChange={(e) => setDisablePassword(e.target.value)}
                    placeholder="Password"
                    className="flex-1 px-3 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                  <button
                    type="button"
                    onClick={async () => {
                      if (!disablePassword) {
                        toast.error("Please enter your password");
                        return;
                      }
                      setMfaLoading(true);
                      try {
                        await authService.disableMFA(disablePassword);
                        toast.success("MFA disabled successfully");
                        await refreshUser();
                        setShowDisableConfirm(false);
                        setDisablePassword("");
                      } catch (err: any) {
                        toast.error(err.response?.data?.error?.message || "Failed to disable MFA");
                      } finally {
                        setMfaLoading(false);
                      }
                    }}
                    disabled={mfaLoading}
                    className="px-4 py-2 bg-red text-white rounded-lg hover:bg-red-dark transition-colors disabled:opacity-50"
                  >
                    {mfaLoading ? "Disabling..." : "Confirm"}
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setShowDisableConfirm(false);
                      setDisablePassword("");
                    }}
                    className="px-4 py-2 border border-gray-3 rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Save Button */}
          <div className="flex justify-end">
            <button
              type="submit"
              disabled={loading}
              className="px-6 py-3 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
            >
              {loading ? "Saving..." : "Save Changes"}
            </button>
          </div>
        </form>
      </div>
    </section>
  );
}
