// * ============================================================
// * API: POST /api/predict — التنبؤ الفوري لطالب واحد
// * Flow: Receive JSON -> run predictSingle() -> return G3, risk %, tier & recs
// * Engine: frontend/src/lib/ml.ts (Logistic Sigmoid + Ridge G3)
// * ============================================================
import { NextResponse } from "next/server";
import { predictSingle, type StudentFeaturesInput } from "@/lib/ml";

export async function POST(request: Request) {
  try {
    // * 1. قراءة مدخلات الطالب من الطلب (Parse Request Body)
    const body = (await request.json()) as StudentFeaturesInput;
    // * 2. تشغيل محرك التنبؤ الفوري (Run In-App ML Scoring)
    const result = predictSingle(body);

    // * 3. إرجاع العلامة المتوقعة ونسبة الخطر والتوصيات (Return JSON)
    return NextResponse.json(result);
  } catch (err) {
    console.error("Predict route error:", err);
    return NextResponse.json({ error: "Prediction failed" }, { status: 500 });
  }
}
