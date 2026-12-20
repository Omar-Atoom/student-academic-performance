// * ============================================================
// * API: POST /api/batch/sample — فحص عيّنة جاهزة من 25 طالباً
// * Flow: 1) Load 25 sample rows  2) Score & summarize batch
// * Source: web_bundle.json + frontend/src/lib/ml.ts
// * ============================================================
import { NextResponse } from "next/server";
import webBundle from "@/data/web_bundle.json";
import { predictSingle, type StudentFeaturesInput } from "@/lib/ml";

export async function POST(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const scenario = searchParams.get("scenario") === "midterm" ? "midterm" : "early";
    // * 1. تحميل العيّنة الجاهزة (Load 25 Sample Students)
    const sample = webBundle.sample_batch as StudentFeaturesInput[];

    // * 2. التنبؤ لكل طالب وتلخيص الدفعة (Score & Summarize Batch)
    const rows = sample.map((row, idx) => {
      const pred = predictSingle({ ...row, scenario });
      return {
        row_num: idx + 1,
        subject: String(row.subject ?? "Math"),
        age: Number(row.age ?? 17),
        failures: Number(row.failures ?? 0),
        absences: Number(row.absences ?? 0),
        G1: row.G1 ?? null,
        G2: row.G2 ?? null,
        pred_G3: Number(pred.pred_g3.toFixed(1)),
        risk_pct: pred.risk_pct,
        risk_tier: pred.risk_tier,
      };
    });

    const highRiskCount = rows.filter((r) => r.risk_pct >= 50).length;
    const meanPredG3 = Number(
      (rows.reduce((acc, r) => acc + r.pred_G3, 0) / Math.max(rows.length, 1)).toFixed(2)
    );

    return NextResponse.json({
      scenario,
      total_students: rows.length,
      high_risk_count: highRiskCount,
      mean_pred_g3: meanPredG3,
      rows,
    });
  } catch (err) {
    console.error("Batch sample route error:", err);
    return NextResponse.json({ error: "Batch sample failed" }, { status: 500 });
  }
}
