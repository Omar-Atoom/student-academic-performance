// * ============================================================
// * API: GET /api/insights — التحليلات والنماذج والأنماط
// * Returns: 33 UCI attributes, IQR outliers, 4 K-Means groups,
// *          Apriori rules, 5-model metrics & feature importance
// * Source : frontend/src/data/web_bundle.json (exported by Python)
// * ============================================================
import { NextResponse } from "next/server";
import webBundle from "@/data/web_bundle.json";

export async function GET() {
  try {
    return NextResponse.json(webBundle.insights);
  } catch (err) {
    console.error("Insights route error:", err);
    return NextResponse.json({ error: "Failed to load insights" }, { status: 500 });
  }
}
