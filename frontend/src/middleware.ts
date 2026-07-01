import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

const PUBLIC_PATHS = [
  "/",
  "/login",
  "/register",
  "/forgot-password",
  "/reset-password",
  "/verify-email",
];

const AUTH_PATHS = ["/login", "/register", "/forgot-password", "/reset-password", "/verify-email"];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const accessToken = request.cookies.get("issueflow_access_token")?.value;

  const isPublic = PUBLIC_PATHS.some(
    (path) => pathname === path || pathname.startsWith(`${path}/`),
  );
  const isAuthPage = AUTH_PATHS.some((path) => pathname.startsWith(path));
  const isProtected = !isPublic;

  // Client-side auth uses localStorage; middleware only handles cookie-based fallback
  // Redirect unauthenticated users away from dashboard if no cookie (optional layer)
  if (isProtected && !accessToken && pathname.startsWith("/overview")) {
    // Allow client-side auth check in layout — don't block if using localStorage
    return NextResponse.next();
  }

  if (isAuthPage && accessToken) {
    return NextResponse.redirect(new URL("/overview", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico).*)"],
};
