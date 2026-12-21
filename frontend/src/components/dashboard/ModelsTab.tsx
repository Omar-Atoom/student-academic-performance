"use client";
// * ============================================================
// * Tab 6: منتصف الفصل و CSV (/MidtermCSV)
// * Owner    : Shurahbil Jamal Alwan (231770)
// * Features : Mid-term G1/G2 predictor, live MAE tester, 25-student/CSV batch screener & ROC chart
// * Data Src : POST /api/predict + POST /api/batch + POST /api/batch/sample + GET /api/insights
// * ============================================================

import React, { useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import {
  Calculator,
  Download,
  FileSpreadsheet,
  Play,
  Upload,
} from "lucide-react";
import type {
  BatchResponse,
  InsightsResponse,
  PredictPayload,
  PredictResponse,
} from "@/lib/api";
import { BorderBeam } from "@/components/ui/BorderBeam";
import { SpotlightCard } from "@/components/ui/SpotlightCard";
import { SpecularButton } from "@/components/ui/SpecularButton";
import { FadeContent } from "@/components/ui/FadeContent";
import {
  GlassNumberInput,
  GlassSelect,
} from "@/components/ui/GlassControls";
import { AnimatedCircularProgressBar } from "@/components/ui/AnimatedCircularProgressBar";
import {
  CHART_AXIS_LINE,
  CHART_AXIS_TICK,
  CHART_GRID_STROKE,
  DarkChartTooltip,
  getRiskTierPillClass,
  getSimpleRiskLabel,
} from "./ChartTheme";
import {
  estimateFinal40,
  g1ToMid30,
  g2ToPart30,
  g3ToUni100,
  getUniGradeLabel,
  midToG1,
  partToG2,
  requiredFinalForPass,
  UNI_PASS_MARK,
} from "@/lib/universityScale";
import { FormulaCard } from "./FormulaCard";

interface ModelsTabProps {
  insights: InsightsResponse;
  midForm: PredictPayload;
  setMidForm: React.Dispatch<React.SetStateAction<PredictPayload>>;
  midPredicting: boolean;
  midPrediction: PredictResponse | null;
  onPredictMidterm: () => void;
  batchScenario: "early" | "midterm";
  setBatchScenario: (val: "early" | "midterm") => void;
  batchLoading: boolean;
  batchResult: BatchResponse | null;
  onRunSampleBatch: () => void;
  onUploadCsv: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onDownloadSampleTemplateCsv: () => void;
  onDownloadBatchCsv: () => void;
}

const ACCENT = "#10b981";

export function ModelsTab({
  insights,
  midForm,
  setMidForm,
  midPredicting,
  midPrediction,
  onPredictMidterm,
  batchScenario,
  setBatchScenario,
  batchLoading,
  batchResult,
  onRunSampleBatch,
  onUploadCsv,
  onDownloadSampleTemplateCsv,
  onDownloadBatchCsv,
}: ModelsTabProps) {
  const [actualGrade, setActualGrade] = useState(15);
  const [scaleMode, setScaleMode] = useState<"uci" | "uni">("uci");
  const [mid30, setMid30] = useState(() => g1ToMid30(midForm.G1));
  const [part30, setPart30] = useState(() => g2ToPart30(midForm.G2));
  const [actualGrade100, setActualGrade100] = useState(75);

  const absError = midPrediction
    ? Math.abs(actualGrade - midPrediction.pred_g3)
    : 0;
  const pred100 = midPrediction ? g3ToUni100(midPrediction.pred_g3) : 0;
  const absError100 = midPrediction ? Math.abs(actualGrade100 - pred100) : 0;
  const estFinal40 = midPrediction
    ? estimateFinal40(pred100, mid30, part30)
    : 0;
  const reqFinal40 = requiredFinalForPass(mid30, part30);

  function handleSwitchScale(next: "uci" | "uni") {
    if (next === "uni") {
      setMid30(g1ToMid30(midForm.G1));
      setPart30(g2ToPart30(midForm.G2));
    }
    setScaleMode(next);
  }

  const compareChartData = insights.binary_models
    .filter((m) => m.scenario_short === "Early")
    .map((em) => {
      const mm = insights.binary_models.find(
        (x) => x.scenario_short === "Midterm" && x.model === em.model
      );
      return {
        model: em.model,
        Early: Number((em.roc_auc * 100).toFixed(1)),
        Midterm: Number(((mm?.roc_auc ?? 0) * 100).toFixed(1)),
      };
    });

  return (
    <FadeContent className="space-y-6">
      {/* Section 1: Mid-Term Predictor + Live MAE Error Tester */}
      <SpotlightCard
        accentColor={ACCENT}
        spotlightColor="rgba(16, 185, 129, 0.14)"
        borderSpotlightColor="rgba(16, 185, 129, 0.42)"
        className="p-5 sm:p-6"
      >
        <div className="mb-4 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="text-lg font-bold text-white">
              {scaleMode === "uni"
                ? "1. فحص منتصف الفصل (مقياس جامعتنا: Mid 30 + مشاركة 30 + Final 40)"
                : "1. فحص منتصف الفصل (مع G1 و G2) + مختبر الخطأ MAE"}
            </h2>
            <p className="mt-0.5 text-xs text-zinc-200">
              إضافة العلامتين ترفع الدقة إلى <strong className="text-emerald-300">90.6%</strong> بمتوسط خطأ{" "}
              <strong className="font-mono text-emerald-300">
                {scaleMode === "uni" ? "4.5 / 100" : "0.90 / 20"}
              </strong>.
            </p>
          </div>

          <div className="inline-flex self-start rounded-xl border border-white/15 bg-[#09090b]/85 p-1 text-[11px] font-bold lg:self-auto">
            <button
              type="button"
              onClick={() => handleSwitchScale("uci")}
              className={`rounded-lg px-2.5 py-1 transition-colors ${
                scaleMode === "uci"
                  ? "border border-emerald-500/40 bg-emerald-500/20 text-emerald-200"
                  : "border border-transparent text-zinc-400 hover:text-white"
              }`}
            >
              مقياس UCI (0–20)
            </button>
            <button
              type="button"
              onClick={() => handleSwitchScale("uni")}
              className={`rounded-lg px-2.5 py-1 transition-colors ${
                scaleMode === "uni"
                  ? "border border-emerald-500/40 bg-emerald-500/20 text-emerald-200"
                  : "border border-transparent text-zinc-400 hover:text-white"
              }`}
            >
              جامعتنا (30 + 30 + 40)
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-12 lg:items-end">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-5 lg:col-span-9">
            <GlassSelect
              label="المادة"
              compact
              value={midForm.subject}
              options={[
                { value: "Math", label: "رياضيات" },
                { value: "Portuguese", label: "برتغالية" },
              ]}
              onChange={(val) => setMidForm({ ...midForm, subject: val })}
            />
            {scaleMode === "uni" ? (
              <>
                <GlassNumberInput
                  label="الميد (0–30)"
                  compact
                  min={0}
                  max={30}
                  step={0.5}
                  value={mid30}
                  onChange={(val) => {
                    const clamped = Math.max(0, Math.min(30, Number.isFinite(val) ? val : 0));
                    setMid30(clamped);
                    setMidForm({ ...midForm, G1: midToG1(clamped) });
                  }}
                />
                <GlassNumberInput
                  label="المشاركة (0–30)"
                  compact
                  min={0}
                  max={30}
                  step={0.5}
                  value={part30}
                  onChange={(val) => {
                    const clamped = Math.max(0, Math.min(30, Number.isFinite(val) ? val : 0));
                    setPart30(clamped);
                    setMidForm({ ...midForm, G2: partToG2(clamped) });
                  }}
                />
              </>
            ) : (
              <>
                <GlassNumberInput label="G1 (0–20)" compact min={0} max={20} value={midForm.G1} onChange={(val) => setMidForm({ ...midForm, G1: val })} />
                <GlassNumberInput label="G2 (0–20)" compact min={0} max={20} value={midForm.G2} onChange={(val) => setMidForm({ ...midForm, G2: val })} />
              </>
            )}
            <GlassNumberInput label="الرسوب السابق" compact min={0} max={4} value={midForm.failures} onChange={(val) => setMidForm({ ...midForm, failures: val })} />
            <GlassNumberInput label="الغياب" compact min={0} max={75} value={midForm.absences} onChange={(val) => setMidForm({ ...midForm, absences: val })} />
          </div>
          <div className="lg:col-span-3">
            <SpecularButton
              type="button"
              variant="emerald"
              onClick={onPredictMidterm}
              disabled={midPredicting}
              className="w-full"
            >
              <Calculator className="h-4 w-4" />
              {midPredicting ? "جاري الحساب..." : "احسب بمنتصف الفصل"}
            </SpecularButton>
          </div>
        </div>

        {scaleMode === "uni" && (
          <div className="mt-3 rounded-xl border border-emerald-500/25 bg-emerald-500/[0.06] px-3.5 py-2 text-[11px] text-zinc-200">
            تحويل شفاف لنموذج UCI (البيانات الأصلية لم تتغير):{" "}
            <span dir="ltr" className="font-mono font-bold text-emerald-300">
              G1 = {midForm.G1.toFixed(1)}/20
            </span>{" "}
            •{" "}
            <span dir="ltr" className="font-mono font-bold text-emerald-300">
              G2 = {midForm.G2.toFixed(1)}/20
            </span>{" "}
            • مجموع الفصل الحالي:{" "}
            <span dir="ltr" className="font-mono font-bold text-white">
              {(mid30 + part30).toFixed(1)}/60
            </span>
          </div>
        )}

        {midPrediction && (
          <div className="mt-5 grid grid-cols-1 gap-4 lg:grid-cols-3">
            <div className="flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-[#09090b]/80 p-4">
              <div className="min-w-0">
                <div className="text-xs text-zinc-400">
                  {scaleMode === "uni" ? "المجموع المتوقع (مقياس جامعتنا)" : "العلامة المتوقعة (G3)"}
                </div>
                <div dir="ltr" className="mt-1 text-right font-mono text-2xl font-bold text-white">
                  {scaleMode === "uni"
                    ? `${pred100.toFixed(1)} / 100`
                    : `${midPrediction.pred_g3.toFixed(1)} / 20`}
                </div>
                {scaleMode === "uni" && (
                  <div className="mt-1.5 space-y-0.5 text-[11px] text-zinc-300">
                    <div>
                      التقدير:{" "}
                      <strong className="text-emerald-300">{getUniGradeLabel(pred100)}</strong>{" "}
                      • الفاينل المتوقع:{" "}
                      <span dir="ltr" className="font-mono font-bold text-white">
                        {estFinal40.toFixed(1)}/40
                      </span>
                    </div>
                    <div className="text-zinc-400">
                      المطلوب للنجاح ({UNI_PASS_MARK}):{" "}
                      <span dir="ltr" className="font-mono text-zinc-200">
                        {reqFinal40.toFixed(1)}/40
                      </span>{" "}
                      • UCI:{" "}
                      <span dir="ltr" className="font-mono text-zinc-200">
                        {midPrediction.pred_g3.toFixed(1)}/20
                      </span>
                    </div>
                  </div>
                )}
              </div>
              <AnimatedCircularProgressBar
                size={78}
                strokeWidth={7}
                value={scaleMode === "uni" ? pred100 : midPrediction.pred_g3}
                max={scaleMode === "uni" ? 100 : 20}
                decimals={1}
                accent={midPrediction.passed_pred ? "emerald" : "rose"}
                unitLabel={scaleMode === "uni" ? "/ 100" : "G3"}
              />
            </div>

            <div className="flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-[#09090b]/80 p-4">
              <div>
                <div className="text-xs text-zinc-400">نسبة خطر الرسوب</div>
                <div className="mt-1 flex items-center gap-2">
                  <span dir="ltr" className="font-mono text-2xl font-bold text-white">
                    {midPrediction.risk_pct}%
                  </span>
                  <span className={`rounded-full border px-2 py-0.5 text-[11px] font-bold ${getRiskTierPillClass(midPrediction.risk_tier)}`}>
                    {getSimpleRiskLabel(midPrediction.risk_tier)}
                  </span>
                </div>
              </div>
              <AnimatedCircularProgressBar
                size={78}
                strokeWidth={7}
                value={midPrediction.risk_pct}
                max={100}
                decimals={1}
                suffix="%"
                accent={midPrediction.risk_tier === "High Risk" ? "rose" : midPrediction.risk_tier === "Medium Risk" ? "amber" : "emerald"}
                unitLabel="RISK"
              />
            </div>

            {/* Interactive MAE Tester */}
            <div className="flex flex-col justify-between rounded-xl border border-emerald-500/25 bg-emerald-500/[0.06] p-4">
              <div className="flex items-center justify-between gap-3">
                <div className="text-xs font-bold text-emerald-200">
                  {scaleMode === "uni"
                    ? "اختبر الخطأ (من 100)"
                    : "اختبر الخطأ |الحقيقية − المتوقعة|"}
                </div>
                <input
                  dir="ltr"
                  type="number"
                  min={0}
                  max={scaleMode === "uni" ? 100 : 20}
                  value={scaleMode === "uni" ? actualGrade100 : actualGrade}
                  onChange={(e) =>
                    scaleMode === "uni"
                      ? setActualGrade100(Number(e.target.value))
                      : setActualGrade(Number(e.target.value))
                  }
                  className="w-16 rounded-lg border border-white/15 bg-[#09090b] px-2 py-1 text-center font-mono text-xs font-bold text-white focus:border-emerald-400 focus:outline-none"
                />
              </div>
              <div className="mt-2 flex items-baseline justify-between">
                <span className="text-[11px] text-zinc-400">
                  {scaleMode === "uni"
                    ? "متوسط خطأ النموذج: 4.5"
                    : "متوسط خطأ النموذج: 0.90"}
                </span>
                <span dir="ltr" className="font-mono text-xl font-bold text-emerald-300">
                  {scaleMode === "uni"
                    ? `|${actualGrade100} − ${pred100.toFixed(1)}| = ${absError100.toFixed(1)}`
                    : `|${actualGrade} − ${midPrediction.pred_g3.toFixed(1)}| = ${absError.toFixed(1)}`}
                </span>
              </div>
            </div>
          </div>
        )}
      </SpotlightCard>

      {/* Section 2: BorderBeam Batch CSV Risk Screener */}
      <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-zinc-900/60 p-5 backdrop-blur-xl sm:p-6">
        <BorderBeam duration={7} />
        <div className="relative z-10 space-y-4">
          <div className="flex flex-col justify-between gap-4 xl:flex-row xl:items-center">
            <div className="flex items-start gap-2.5">
              <span className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-emerald-500/30 bg-emerald-500/15 text-emerald-400">
                <FileSpreadsheet className="h-4 w-4" />
              </span>
              <div>
                <h2 className="text-base font-bold text-white">
                  2. فحص صف كامل بملف CSV (Batch Screener)
                </h2>
                <p className="text-xs text-zinc-400">
                  افحص 25 طالباً جاهزين أو ارفع ملف الصف الخاص بك.
                </p>
              </div>
            </div>

            <div className="flex flex-col items-stretch gap-2.5 rounded-xl border border-white/10 bg-[#09090b]/80 p-3 sm:flex-row sm:flex-wrap sm:items-center">
              <GlassSelect
                compact
                className="sm:w-48"
                value={batchScenario}
                options={[
                  { value: "early", label: "بداية الفصل (بدون علامات)" },
                  { value: "midterm", label: "منتصف الفصل (مع G1/G2)" },
                ]}
                onChange={(val) => setBatchScenario(val)}
              />
              <SpecularButton type="button" variant="emerald" onClick={onRunSampleBatch} disabled={batchLoading} className="px-3.5 py-1.5 text-xs">
                <Play className="h-3.5 w-3.5" />
                {batchLoading ? "جاري الفحص..." : "فحص 25 طالب تجريبي"}
              </SpecularButton>
              <button
                type="button"
                onClick={onDownloadSampleTemplateCsv}
                className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-white/10 bg-zinc-900 px-3 py-1.5 text-xs font-semibold text-zinc-200 hover:border-white/25"
              >
                <Download className="h-3.5 w-3.5 text-zinc-400" />
                قالب CSV
              </button>
              <label className="inline-flex cursor-pointer items-center justify-center gap-1.5 rounded-xl border border-white/10 bg-zinc-900 px-3 py-1.5 text-xs font-semibold text-zinc-200 hover:border-white/25">
                <Upload className="h-3.5 w-3.5 text-zinc-400" />
                رفع ملف CSV
                <input type="file" accept=".csv" onChange={onUploadCsv} className="hidden" />
              </label>
              {batchResult && (
                <button
                  type="button"
                  onClick={onDownloadBatchCsv}
                  className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-emerald-500/35 bg-emerald-500/15 px-3 py-1.5 text-xs font-bold text-emerald-300 hover:bg-emerald-500/25"
                >
                  <Download className="h-3.5 w-3.5" />
                  تحميل النتائج
                </button>
              )}
            </div>
          </div>

          {batchResult && (
            <div className="space-y-3">
              <div className="flex flex-wrap gap-2 text-xs">
                <span className="rounded-full border border-white/10 bg-[#09090b]/85 px-3 py-1 font-mono text-zinc-200">
                  المفحوصون: <strong>{batchResult.total_students}</strong>
                </span>
                <span className="rounded-full border border-rose-500/35 bg-rose-500/15 px-3 py-1 font-mono text-rose-300">
                  يحتاجون مساعدة: <strong>{batchResult.high_risk_count}</strong>
                </span>
                <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/35 bg-emerald-500/15 px-3 py-1 text-emerald-300">
                  <span>متوسط</span>
                  <span dir="ltr" className="font-mono font-bold">
                    G3: {batchResult.mean_pred_g3}
                  </span>
                </span>
              </div>

              <div className="max-h-72 overflow-auto rounded-xl border border-white/10 bg-[#09090b]/70">
                <table className="w-full text-right text-xs">
                  <thead className="sticky top-0 border-b border-white/10 bg-zinc-900 font-bold text-zinc-300">
                    <tr>
                      <th className="px-3 py-2">#</th>
                      <th className="px-3 py-2">Subject</th>
                      <th className="px-3 py-2">Age</th>
                      <th className="px-3 py-2">Failures</th>
                      <th className="px-3 py-2">Absences</th>
                      <th className="px-3 py-2">Pred G3</th>
                      <th className="px-3 py-2">Risk %</th>
                      <th className="px-3 py-2">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/5">
                    {batchResult.rows.map((r) => (
                      <tr key={r.row_num} className="hover:bg-white/[0.03]">
                        <td className="px-3 py-2 font-mono text-zinc-400">{r.row_num}</td>
                        <td className="px-3 py-2 text-zinc-200">{r.subject}</td>
                        <td className="px-3 py-2 font-mono text-zinc-300">{r.age}</td>
                        <td className="px-3 py-2 font-mono text-zinc-300">{r.failures}</td>
                        <td className="px-3 py-2 font-mono text-zinc-300">{r.absences}</td>
                        <td className="px-3 py-2 font-mono font-bold text-white">{r.pred_G3}</td>
                        <td dir="ltr" className="px-3 py-2 text-right font-mono text-zinc-300">{r.risk_pct}%</td>
                        <td className="px-3 py-2">
                          <span className={`inline-flex rounded-full border px-2.5 py-0.5 text-[11px] font-bold ${getRiskTierPillClass(r.risk_tier)}`}>
                            {getSimpleRiskLabel(r.risk_tier)}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Section 3: 5-Model Comparison */}
      <div className="rounded-2xl border border-white/10 bg-zinc-900/55 p-5 backdrop-blur-xl">
        <h3 className="mb-3 text-base font-bold text-white">
          3. مقارنة النماذج الـ 5 (ROC-AUC %)
        </h3>
        <div dir="ltr" className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={compareChartData}>
              <CartesianGrid strokeDasharray="3 3" stroke={CHART_GRID_STROKE} vertical={false} />
              <XAxis dataKey="model" tick={{ fill: "#a1a1aa", fontSize: 10 }} axisLine={CHART_AXIS_LINE} tickLine={false} />
              <YAxis domain={[50, 100]} unit="%" tick={CHART_AXIS_TICK} axisLine={false} tickLine={false} />
              <Tooltip cursor={{ fill: "rgba(255,255,255,0.04)" }} content={<DarkChartTooltip valueSuffix="%" />} />
              <Legend wrapperStyle={{ fontSize: "12px", color: "#a1a1aa" }} />
              <Bar isAnimationActive={false} dataKey="Early" name="Early Warning" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              <Bar isAnimationActive={false} dataKey="Midterm" name="Mid-Term" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <FormulaCard
        title="القانون العام لمتوسط الخطأ MAE ودقة منتصف الفصل"
        accentHex={ACCENT}
        generalFormula="MAE = (1 / n) × Σ |y_i − ŷ_i|   |   Accuracy (%) = (Correct / Total) × 100"
        arabicFormula="متوسط الخطأ المطلق = مجموع القيمة المطلقة للفرق بين العلامة الحقيقية والمتوقعة ÷ عدد الطلاب"
        symbols={[
          { symbol: "MAE", meaning: "متوسط الخطأ بالعلامات من 20 (كلما قلّ كان أدق)" },
          { symbol: "n", meaning: "عدد طلاب الاختبار (214 طالباً)" },
          { symbol: "y_i", meaning: `العلامة الحقيقية للطالب (اختبارك الحالي = ${actualGrade})` },
          { symbol: "ŷ_i", meaning: `العلامة المتوقعة من النموذج (${midPrediction ? midPrediction.pred_g3.toFixed(1) : "—"})` },
          { symbol: "| ... |", meaning: "القيمة المطلقة لإزالة الإشارة السالبة" },
          { symbol: "Accuracy", meaning: "نسبة التوقعات الصحيحة (ناجح / راسب)" },
        ]}
        example={
          midPrediction
            ? `في مختبرك: |${actualGrade} − ${midPrediction.pred_g3.toFixed(1)}| = ${absError.toFixed(1)} علامة. ومتوسط خطأ النموذج الكلي بمنتصف الفصل = 0.90 من 20 (دقة 90.6%).`
            : "متوسط خطأ النموذج بمنتصف الفصل = 0.90 علامة من 20 ودقة التصنيف ≈ 90.6%."
        }
      />
    </FadeContent>
  );
}
