"use client";

import { useState, useEffect, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { authService } from "@/services/authService";
import { useAuth } from "@/app/context/AuthContext";
import toast from "react-hot-toast";

function SetupMFAContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { user, refreshUser, loading: authLoading } = useAuth();
  const mandatory = searchParams.get("mandatory") === "true";

  const [step, setStep] = useState<"method" | "initiate" | "confirm">("method");
  const [method, setMethod] = useState<"app" | "email">("app");
  const [loading, setLoading] = useState(false);
  const [qrCode, setQrCode] = useState("");
  const [secret, setSecret] = useState("");
  const [backupCodes, setBackupCodes] = useState<string[]>([]);
  const [mfaCode, setMfaCode] = useState("");
  const [emailSent, setEmailSent] = useState(false);
  const [showBackupCodes, setShowBackupCodes] = useState(false);
  const [error, setError] = useState("");

  const downloadBackupCodes = (format: "txt" | "json" | "pdf") => {
    const content = backupCodes.join("\n");
    let blob: Blob;
    let filename: string;

    if (format === "json") {
      blob = new Blob([JSON.stringify({ backup_codes: backupCodes }, null, 2)], { type: "application/json" });
      filename = "mfa-backup-codes.json";
    } else if (format === "pdf") {
      const pdfContent = `
MFA Backup Codes - TechNova
Generated: ${new Date().toLocaleString()}

Your backup codes (save these in a safe place):
${backupCodes.map((code, i) => `${i + 1}. ${code}`).join("\n")}

Note: Each code can only be used once.
      `;
      blob = new Blob([pdfContent], { type: "text/plain" });
      filename = "mfa-backup-codes.txt";
    } else {
      blob = new Blob([content], { type: "text/plain" });
      filename = "mfa-backup-codes.txt";
    }

    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  useEffect(() => {
    if (authLoading) {
      return;
    }

    // Redirect to login if not authenticated
    if (user === null) {
      router.push(`/signin?next=${encodeURIComponent(window.location.pathname + window.location.search)}`);
      return;
    }
    // Redirect to dashboard if MFA already enabled
    if (user?.mfa_enabled) {
      router.push("/dashboard");
      return;
    }
    // Redirect to login if email not verified
    if (user && !user.is_verified) {
      router.push("/signin");
      return;
    }
  }, [user, router, authLoading]);

  if (authLoading) {
    return <LoadingFallback />;
  }

  const handleSelectMethod = async (selectedMethod: "app" | "email") => {
    setMethod(selectedMethod);
    setLoading(true);
    setError("");

    try {
      if (selectedMethod === "email") {
        await authService.enableEmailMFA();
        setEmailSent(true);
        setStep("confirm");
      } else {
        const result = await authService.enableMFA();
        setQrCode(result.qr_code);
        setSecret(result.secret);
        setBackupCodes(result.backup_codes);
        setStep("confirm");
      }
    } catch (err: any) {
      console.error("Enable MFA error:", err);
      const message = err.response?.data?.error?.message || "Failed to enable MFA";
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  const handleConfirm = async () => {
    if (!mfaCode) {
      setError("Please enter the verification code");
      return;
    }

    setLoading(true);
    setError("");

    try {
      if (method === "email") {
        await authService.confirmEmailMFA(mfaCode);
      } else {
        await authService.confirmMFA(mfaCode);
      }
      toast.success("MFA enabled successfully!");
      await refreshUser();
      router.push(mandatory ? "/dashboard" : "/dashboard/settings");
    } catch (err: any) {
      console.error("Confirm MFA error:", err);
      const message = err.response?.data?.error?.message || "Invalid verification code";
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  const handleResendEmail = async () => {
    setLoading(true);
    try {
      await authService.enableEmailMFA();
      setEmailSent(true);
      toast.success("Code resent to your email");
    } catch (err: any) {
      toast.error("Failed to resend code");
    } finally {
      setLoading(false);
    }
  };

  const handleSkip = () => {
    router.push("/signin");
  };

  if (user?.mfa_enabled && !mandatory) {
    return null;
  }

  return (
    <section className="py-20">
      <div className="container">
        <div className="max-w-lg mx-auto">
          <div className="bg-white rounded-xl border border-gray-3 p-8">
            <div className="text-center mb-6">
              <div className="w-16 h-16 bg-blue-light rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
              </div>
              <h2 className="font-bold text-2xl text-dark">Set Up Two-Factor Authentication</h2>
              {mandatory && (
                <p className="text-gray-5 mt-2">Required for account security</p>
              )}
            </div>

            {error && (
              <div className="bg-red-light border border-red text-red px-4 py-3 rounded-lg mb-4">
                {error}
              </div>
            )}

            {step === "method" && (
              <div className="space-y-4">
                <p className="text-gray-5 mb-4">
                  Choose how you want to receive your verification codes:
                </p>
                
                <button
                  onClick={() => handleSelectMethod("app")}
                  disabled={loading}
                  className="w-full p-4 border border-gray-3 rounded-lg hover:border-blue hover:bg-blue-light/50 transition-colors text-left"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                      <svg className="w-5 h-5 text-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z" />
                      </svg>
                    </div>
                    <div>
                      <p className="font-medium text-dark">Authenticator App</p>
                      <p className="text-sm text-gray-5">Use Google Authenticator, Authy, etc.</p>
                    </div>
                  </div>
                </button>

                <button
                  onClick={() => handleSelectMethod("email")}
                  disabled={loading}
                  className="w-full p-4 border border-gray-3 rounded-lg hover:border-blue hover:bg-blue-light/50 transition-colors text-left"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
                      <svg className="w-5 h-5 text-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                      </svg>
                    </div>
                    <div>
                      <p className="font-medium text-dark">Email</p>
                      <p className="text-sm text-gray-5">Receive codes via email</p>
                    </div>
                  </div>
                </button>

                {!mandatory && (
                  <button
                    onClick={handleSkip}
                    className="w-full py-2 text-gray-5 hover:text-dark transition-colors"
                  >
                    Skip for now
                  </button>
                )}
              </div>
            )}

            {step === "confirm" && method === "app" && (
              <div className="space-y-6">
                <div className="text-center">
                  <p className="text-sm text-gray-5 mb-3">Scan this QR code with your authenticator app</p>
                  {qrCode && (
                    <div className="inline-block p-4 bg-white border rounded-lg">
                      <img
                        src={`data:image/png;base64,${qrCode}`}
                        alt="MFA QR Code"
                        className="w-48 h-48"
                      />
                    </div>
                  )}
                </div>

                {secret && (
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <p className="text-sm text-gray-5 mb-2">Or enter this code manually:</p>
                    <p className="font-mono text-lg text-dark text-center tracking-wider">{secret}</p>
                  </div>
                )}

                <div>
                  <label className="block text-sm font-medium text-gray-7 mb-2">
                    Enter the 6-digit code from your app
                  </label>
                  <input
                    type="text"
                    value={mfaCode}
                    onChange={(e) => setMfaCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                    placeholder="000000"
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue text-center text-lg tracking-widest"
                    maxLength={6}
                  />
                </div>

                <button
                  onClick={handleConfirm}
                  disabled={loading || mfaCode.length !== 6}
                  className="w-full py-2 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
                >
                  {loading ? "Verifying..." : "Verify & Enable MFA"}
                </button>

                <button
                  onClick={() => setShowBackupCodes(!showBackupCodes)}
                  className="w-full text-sm text-blue hover:underline"
                >
                  {showBackupCodes ? "Hide" : "Show"} Backup Codes
                </button>

                {showBackupCodes && backupCodes.length > 0 && (
                  <div className="bg-yellow-light border border-yellow p-4 rounded-lg">
                    <p className="text-sm font-medium text-yellow-dark mb-3">
                      Save these backup codes in a safe place. You can use them to access your account if you lose your authenticator device.
                    </p>
                    <div className="grid grid-cols-2 gap-2 mb-4">
                      {backupCodes.map((code, index) => (
                        <code key={index} className="font-mono text-sm bg-white px-2 py-1 rounded text-center">
                          {code}
                        </code>
                      ))}
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => downloadBackupCodes("txt")}
                        className="flex-1 py-2 text-sm bg-white border border-gray-3 rounded-lg hover:bg-gray-50 transition-colors"
                      >
                        Download TXT
                      </button>
                      <button
                        onClick={() => downloadBackupCodes("json")}
                        className="flex-1 py-2 text-sm bg-white border border-gray-3 rounded-lg hover:bg-gray-50 transition-colors"
                      >
                        Download JSON
                      </button>
                    </div>
                  </div>
                )}
              </div>
            )}

            {step === "confirm" && method === "email" && (
              <div className="space-y-6">
                {emailSent && (
                  <div className="bg-green-light border border-green p-4 rounded-lg text-center">
                    <p className="text-green-dark">
                      A one-time verification code has been sent to your email address. It expires in 5 minutes.
                    </p>
                  </div>
                )}

                <div>
                  <label className="block text-sm font-medium text-gray-7 mb-2">
                    Enter the 6-digit code from your email
                  </label>
                  <input
                    type="text"
                    value={mfaCode}
                    onChange={(e) => setMfaCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                    placeholder="000000"
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue text-center text-lg tracking-widest"
                    maxLength={6}
                  />
                </div>

                <button
                  onClick={handleConfirm}
                  disabled={loading || mfaCode.length !== 6}
                  className="w-full py-2 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50"
                >
                  {loading ? "Verifying..." : "Verify & Enable MFA"}
                </button>

                <button
                  onClick={handleResendEmail}
                  disabled={loading}
                  className="w-full text-sm text-blue hover:underline"
                >
                  Resend code
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}

function LoadingFallback() {
  return (
    <section className="py-20">
      <div className="container">
        <div className="max-w-lg mx-auto">
          <div className="bg-white rounded-xl border border-gray-3 p-8">
            <div className="text-center">
              <div className="w-16 h-16 bg-blue-light rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-blue animate-pulse" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
              </div>
              <p className="text-gray-5">Loading...</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function SetupMFAPage() {
  return (
    <Suspense fallback={<LoadingFallback />}>
      <SetupMFAContent />
    </Suspense>
  );
}
