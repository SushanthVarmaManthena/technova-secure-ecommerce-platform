import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/+$/, "") || "http://localhost:8000/api/v1";

const isProtectedDashboardPath = (pathname: string): boolean => {
  return pathname.startsWith("/dashboard") || pathname.startsWith("/admin");
};

const buildRedirectUrl = (req: NextRequest, destination: string): URL => {
  return new URL(destination, req.url);
};

const redirectToSignin = (req: NextRequest): NextResponse => {
  const next = encodeURIComponent(`${req.nextUrl.pathname}${req.nextUrl.search}`);
  return NextResponse.redirect(buildRedirectUrl(req, `/signin?next=${next}`));
};

const redirectToMfaSetup = (req: NextRequest): NextResponse => {
  return NextResponse.redirect(buildRedirectUrl(req, "/setup-mfa?mandatory=true"));
};

export async function proxy(req: NextRequest) {
  const { pathname } = req.nextUrl;

  if (!isProtectedDashboardPath(pathname)) {
    return NextResponse.next();
  }

  const cookieHeader = req.headers.get("cookie");
  if (!cookieHeader) {
    return redirectToSignin(req);
  }

  try {
    const response = await fetch(`${API_BASE_URL}/accounts/me/`, {
      method: "GET",
      headers: {
        cookie: cookieHeader,
        accept: "application/json",
      },
      cache: "no-store",
    });

    if (!response.ok) {
      return redirectToSignin(req);
    }

    const user = await response.json();

    if (!user?.is_verified) {
      return redirectToSignin(req);
    }

    if (!user?.mfa_enabled) {
      return redirectToMfaSetup(req);
    }

    return NextResponse.next();
  } catch (error) {
    return redirectToSignin(req);
  }
}

export const config = {
  matcher: ["/dashboard/:path*", "/admin/:path*"],
};
