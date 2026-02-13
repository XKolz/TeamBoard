import { NextRequest, NextResponse } from "next/server";

const BACKEND_API_URL = (process.env.BACKEND_API_URL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api").replace(/\/$/, "");

export async function GET(request: NextRequest) {
  return NextResponse.redirect(new URL("/register", request.url));
}

export async function POST(request: NextRequest) {
  const body = await request.text();

  const response = await fetch(`${BACKEND_API_URL}/auth/register/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body,
  });

  const responseText = await response.text();
  return new NextResponse(responseText, {
    status: response.status,
    headers: {
      "Content-Type": response.headers.get("Content-Type") || "application/json",
    },
  });
}
