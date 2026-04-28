"use client";

import { useState, useEffect, useMemo, Suspense } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/app/context/AuthContext";
import { authService } from "@/services/authService";
import toast from "react-hot-toast";
import { useSearchParams } from "next/navigation";

const getSafeRedirectPath = (value: string | null | undefined): string => {
  if (!value) return "/dashboard";

  const decoded = decodeURIComponent(value).trim();
  if (!decoded.startsWith("/") || decoded.startsWith("//")) {
    return "/dashboard";
  }

  if (decoded.startsWith("/signin")) {
    return "/dashboard";
  }

  return decoded;
};

function SignInForm() {
  const { login, user, loading: authLoading } = useAuth();
  const router = useRouter();
  const searchParams = useSearchParams();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [mfaRequired, setMfaRequired] = useState(false);
  const [mfaMethod, setMfaMethod] = useState<"app" | "email">("app");
  const [tempToken, setTempToken] = useState("");
  const [userId, setUserId] = useState("");
  const [mfaCode, setMfaCode] = useState("");
  const [emailSent, setEmailSent] = useState(false);
  const nextUrl = useMemo(() => {
    const explicitNext = searchParams.get("next");
    const callbackUrl = searchParams.get("callbackUrl");
    return getSafeRedirectPath(explicitNext || callbackUrl || "/dashboard");
  }, [searchParams]);

  // Show session expired message if redirected from expired session
  useEffect(() => {
    if (searchParams.get('session_expired') === 'true') {
      toast.error('Your session has expired. Please sign in again.');
    }
  }, [searchParams]);

  // If already authenticated, leave signin page immediately.
  useEffect(() => {
    if (!authLoading && user) {
      if (user.is_verified && !user.mfa_enabled) {
        router.replace("/setup-mfa?mandatory=true");
      } else {
        router.replace(nextUrl);
      }
    }
  }, [authLoading, user, nextUrl, router]);

  const resetMFAState = () => {
    setMfaRequired(false);
    setMfaCode("");
    setTempToken("");
    setUserId("");
    setEmailSent(false);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await authService.login({ email, password });
      // console.log("Login response:", response);

      // Check if MFA is required
      if (response.requires_mfa) {
        setMfaRequired(true);
        setTempToken(response.temp_token);
        setUserId(response.user_id);
        setMfaMethod(response.mfa_method || "app");
        
        // If email MFA, send the code immediately
        if (response.mfa_method === "email") {
          await handleSendEmailCode(response.temp_token, response.user_id);
        } else {
          toast.success("Please enter your MFA code");
        }
      } else {
        // Login successful - cookies are set by backend
        const loggedInUser = await login();
        if (!loggedInUser) {
          toast.error("Login succeeded but session is not ready. Please try again.");
          return;
        }
        toast.success("Signed in successfully!");
        if (loggedInUser.is_verified && !loggedInUser.mfa_enabled) {
          router.replace("/setup-mfa?mandatory=true");
        } else {
          router.replace(nextUrl);
        }
      }
    } catch (error: any) {
      console.error("Login error:", error);
      const message = error.response?.data?.error?.message || "Invalid email or password";
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  const handleSendEmailCode = async (tempTokenArg?: string, userIdArg?: string) => {
    const token = tempTokenArg ?? tempToken;
    const id = userIdArg ?? userId;

    if (!token || !id) {
      toast.error("MFA session is missing. Please sign in again.");
      resetMFAState();
      return;
    }

    try {
      await authService.sendEmailMFA(token, id);
      setEmailSent(true);
    } catch (error: any) {
      console.error("Send email MFA error:", error);
      const message = error.response?.data?.error?.message || "Failed to send MFA code";
      
      if (message.includes("expired MFA session")) {
        toast.error("Your MFA session has expired. Please sign in again.");
        resetMFAState();
      } else {
        toast.error(message);
      }
    }
  };

  const handleMFASubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      await authService.verifyMFA(tempToken, mfaCode, mfaMethod);
      // MFA verification successful - cookies are set by backend
      resetMFAState();
      const loggedInUser = await login();
      if (!loggedInUser) {
        toast.error("Verification succeeded but session is not ready. Please try again.");
        return;
      }
      toast.success("Signed in successfully!");
      if (loggedInUser.is_verified && !loggedInUser.mfa_enabled) {
        router.replace("/setup-mfa?mandatory=true");
      } else {
        router.replace(nextUrl);
      }
    } catch (error: any) {
      console.error("MFA verification error:", error);
      const message = error.response?.data?.error?.message || "Invalid MFA code";
      
      if (message.includes("expired MFA session")) {
        toast.error("Your MFA session has expired. Please sign in again.");
        resetMFAState();
      } else {
        toast.error(message);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleResendCode = async () => {
    if (mfaMethod === "email") {
      await handleSendEmailCode();
    }
  };

  if (mfaRequired) {
    return (
      <section className="py-20">
        <div className="container">
          <div className="max-w-md mx-auto">
            <div className="bg-white rounded-xl border border-gray-3 p-8">
              <h2 className="font-bold text-2xl text-dark text-center mb-6">
                {mfaMethod === "email" ? "Email Verification" : "Authenticator Verification"}
              </h2>

              {mfaMethod === "email" && emailSent && (
                <div className="bg-green-light border border-green text-green-dark px-4 py-3 rounded-lg mb-4 text-center">
                  A one-time verification code has been sent to your email. It expires in 5 minutes.
                </div>
              )}

              <p className="text-center text-dark-4 mb-6">
                {mfaMethod === "email" 
                  ? "Enter the 6-digit code sent to your email"
                  : "Enter the 6-digit code from your authenticator app"}
              </p>

              <form onSubmit={handleMFASubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">
                    {mfaMethod === "email" ? "Email code" : "Authenticator code"}
                  </label>
                  <input
                    type="text"
                    value={mfaCode}
                    onChange={(e) => setMfaCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                    required
                    maxLength={6}
                    pattern="[0-9]{6}"
                    placeholder="000000"
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue text-center text-2xl tracking-widest"
                  />
                </div>

                <button
                  type="submit"
                  disabled={loading || mfaCode.length !== 6}
                  className="w-full py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:bg-gray-400"
                >
                  {loading ? "Verifying..." : mfaMethod === "email" ? "Verify Email Code" : "Verify App Code"}
                </button>

                {mfaMethod === "email" && (
                  <button
                    type="button"
                    onClick={handleResendCode}
                    disabled={loading}
                    className="w-full py-2 text-sm text-blue hover:underline"
                  >
                    Resend code
                  </button>
                )}

                <button
                  type="button"
                  onClick={resetMFAState}
                  className="w-full py-2 text-dark-4 hover:text-dark transition-colors"
                >
                  Back to login
                </button>
              </form>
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
            <h2 className="font-bold text-2xl text-dark text-center mb-6">Sign In</h2>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Email</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-dark mb-1">Password</label>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                />
              </div>

              <div className="flex items-center justify-between">
                <label className="flex items-center gap-2">
                  <input type="checkbox" className="w-4 h-4 text-blue rounded" />
                  <span className="text-sm text-dark-4">Remember me</span>
                </label>
                <Link href="/forgot-password" className="text-sm text-blue hover:underline">
                  Forgot password?
                </Link>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:bg-gray-400"
              >
                {loading ? "Signing In..." : "Sign In"}
              </button>
            </form>

            <p className="text-center text-dark-4 mt-6">
              Don't have an account?{" "}
              <Link href="/signup" className="text-blue hover:underline">
                Sign up
              </Link>
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}

function SignInFormWithSuspense() {
  return (
    <Suspense fallback={
      <section className="py-20">
        <div className="container">
          <div className="max-w-md mx-auto">
            <div className="bg-white rounded-xl border border-gray-3 p-8">
              <div className="flex items-center justify-center min-h-[200px]">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue"></div>
              </div>
            </div>
          </div>
        </div>
      </section>
    }>
      <SignInForm />
    </Suspense>
  );
}

export default function SignInPage() {
  return <SignInFormWithSuspense />;
}
