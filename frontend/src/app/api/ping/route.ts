// * ============================================================
// * API: GET / HEAD /api/ping — نقطة نبض سريعة (Keep-Alive)
// * Lightweight, zero-DB ping endpoint for monitoring bots (UptimeRobot)
// * ============================================================
import { NextResponse } from "next/server";

const NO_STORE_HEADERS = {
  "Cache-Control": "no-store, max-age=0",
};

export async function GET() {
  return NextResponse.json(
    { status: "ok", time: new Date().toISOString() },
    { status: 200, headers: NO_STORE_HEADERS }
  );
}

export async function HEAD() {
  return new NextResponse(null, {
    status: 200,
    headers: NO_STORE_HEADERS,
  });
}
