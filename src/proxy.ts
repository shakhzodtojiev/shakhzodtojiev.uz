import { NextResponse, type NextRequest } from "next/server";
import { PLAYGROUND } from "@/lib/rust";

/** Only our own scripts run on a page: every request gets a new nonce. */
export function proxy(request: NextRequest) {
  const nonce = Buffer.from(crypto.randomUUID()).toString("base64");
  const dev = process.env.NODE_ENV === "development";
  const policy = [
    "default-src 'self'",
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'${dev ? " 'unsafe-eval'" : ""}`,
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data:",
    // Exercises send their code here when the visitor presses a button.
    `connect-src 'self' ${PLAYGROUND}${dev ? " ws:" : ""}`,
    "object-src 'none'",
    "base-uri 'none'",
    // With JavaScript off, the sign-in form goes to these addresses.
    "form-action 'self' https://accounts.google.com https://oauth.telegram.org https://github.com",
    "frame-ancestors 'none'",
  ].join("; ");

  const headers = new Headers(request.headers);
  headers.set("x-nonce", nonce);
  headers.set("Content-Security-Policy", policy);
  const response = NextResponse.next({ request: { headers } });
  response.headers.set("Content-Security-Policy", policy);
  return response;
}

export const config = {
  matcher: "/((?!api|_next/static|_next/image|.*\\..*).*)",
};
