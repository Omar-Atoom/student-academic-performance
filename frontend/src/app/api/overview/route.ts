// * ============================================================
// * API: GET /api/overview — النظرة العامة والمؤشرات الأساسية
// * Returns: KPIs, grade/failure chart series, course & team info
// * Source : frontend/src/data/web_bundle.json (exported by Python)
// * ============================================================
import { NextResponse } from "next/server";
import webBundle from "@/data/web_bundle.json";

export async function GET() {
  try {
    return NextResponse.json(webBundle.overview);
  } catch (err) {
    console.error("Overview route error:", err);
    return NextResponse.json({ error: "Failed to load overview" }, { status: 500 });
  }
}
