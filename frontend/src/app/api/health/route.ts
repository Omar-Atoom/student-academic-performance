// * ============================================================
// * API: GET / HEAD /api/health — نقطة فحص الاستمرارية (Keep-Alive)
// * Lightweight, zero-DB health check for UptimeRobot & ServerWakeupBanner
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
