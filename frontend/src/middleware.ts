import { type NextRequest, NextResponse } from "next/server";

export function middleware(request: NextRequest) {
  const backendUrl = process.env.BACKEND_URL || "http://localhost:8000";
  const path = request.nextUrl.pathname.replace(/^\/api/, "");
  const search = request.nextUrl.search;
  return NextResponse.rewrite(new URL(`${path}${search}`, backendUrl));
}

export const config = {
  matcher: "/api/:path*",
};
