// * ============================================================
// * API: POST /api/batch — فحص دفعة طلاب من ملف CSV مرفوع
// * Flow: 1) Parse CSV  2) Convert types & score each row  3) Summarize batch
// * Engine: frontend/src/lib/ml.ts (predictSingle)
// * ============================================================
import { NextResponse } from "next/server";
import { predictSingle, type StudentFeaturesInput } from "@/lib/ml";

const MAX_CSV_BYTES = 2 * 1024 * 1024; // 2 MB limit
const MAX_CSV_ROWS = 5000;

// * ------------------------------------------------------------
// * 1. محلل ملف CSV (CSV Parser — supports "," and ";")
// * ------------------------------------------------------------
function parseCsvRows(text: string): Record<string, string>[] {
  const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 0);
  if (lines.length < 2) return [];
  const delim = lines[0].includes(";") ? ";" : ",";
  const headers = lines[0].split(delim).map((h) => h.trim().replace(/^"|"$/g, ""));
  return lines.slice(1).map((line) => {
    const vals = line.split(delim).map((v) => v.trim().replace(/^"|"$/g, ""));
    const obj: Record<string, string> = {};
    headers.forEach((h, i) => {
      obj[h] = vals[i] ?? "";
    });
    return obj;
  });
}

export async function POST(request: Request) {
  try {
    const formData = await request.formData();
    const file = formData.get("file");
    const scenario = formData.get("scenario") === "midterm" ? "midterm" : "early";

    if (!(file instanceof File)) {
      return NextResponse.json({ error: "Missing CSV file" }, { status: 400 });
    }

    if (file.size > MAX_CSV_BYTES) {
      return NextResponse.json(
        { error: "CSV file too large (max 2MB)" },
        { status: 413 }
      );
    }

    const csvText = await file.text();
    const rawRows = parseCsvRows(csvText);
    if (rawRows.length === 0) {
      return NextResponse.json({ error: "CSV file is empty" }, { status: 400 });
    }
    if (rawRows.length > MAX_CSV_ROWS) {
      return NextResponse.json(
        { error: "Too many rows (max 5,000)" },
        { status: 400 }
      );
    }

    // * ------------------------------------------------------------
    // * 2. تحويل القيم الرقمية والتنبؤ لكل طالب (Type Conversion & Scoring)
    // * ------------------------------------------------------------
    const numFields = new Set([
      "age", "Medu", "Fedu", "traveltime", "studytime", "failures",
      "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences", "G1", "G2",
    ]);

    const rows = rawRows.map((raw, idx) => {
      const typed: Record<string, unknown> = { scenario };
      for (const [k, v] of Object.entries(raw)) {
        typed[k] = numFields.has(k) && v !== "" ? Number(v) : v;
      }
      const input = typed as StudentFeaturesInput;
      const pred = predictSingle(input);
      return {
        row_num: idx + 1,
        subject: String(input.subject ?? "Math"),
        age: Number(input.age ?? 17),
        failures: Number(input.failures ?? 0),
        absences: Number(input.absences ?? 0),
        G1: input.G1 !== undefined ? Number(input.G1) : null,
        G2: input.G2 !== undefined ? Number(input.G2) : null,
        pred_G3: Number(pred.pred_g3.toFixed(1)),
        risk_pct: pred.risk_pct,
        risk_tier: pred.risk_tier,
      };
    });

    // * ------------------------------------------------------------
    // * 3. تجميع ملخص الدفعة وإرجاعه (Batch Summary Response)
    // * ------------------------------------------------------------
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
    console.error("Batch upload route error:", err);
    return NextResponse.json({ error: "CSV batch screening failed" }, { status: 500 });
  }
}
