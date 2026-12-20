"use client";
// * ============================================================
// * Tab 3: الفحص المبكر (/EarlyCheck)
// * Owner    : Arafa Nimer Halawah (221780)
// * Features : Start-of-term calculator (no G1/G2), 3 presets, risk gauges, Arabic tips & CSV export
// * Data Src : POST /api/predict (scenario: "early")
// * ============================================================

import React from "react";
import {
  Calculator,
  ShieldCheck,
  AlertTriangle,
  AlertOctagon,
  CheckCircle2,
  Download,
} from "lucide-react";
import type {
  PredictPayload,
  PredictResponse,
} from "@/lib/api";
import { BorderBeam } from "@/components/ui/BorderBeam";
import { SpotlightCard } from "@/components/ui/SpotlightCard";
import {
  AnimatedCircularProgressBar,
  type RiskAccent,
} from "@/components/ui/AnimatedCircularProgressBar";
import { SpecularButton } from "@/components/ui/SpecularButton";
import { FadeContent } from "@/components/ui/FadeContent";
import { CountUp } from "@/components/ui/CountUp";
import {
  GlassAccordion,
  GlassNumberInput,
  GlassSelect,
  GlassSlider,
} from "@/components/ui/GlassControls";
import {
  downloadCsvFile,
  getRiskTierPillClass,
  getSimpleRiskLabel,
  translateRecommendation,
} from "./ChartTheme";
import {
  g3ToUni100,
  getUniGradeLabel,
  UNI_PASS_MARK,
} from "@/lib/universityScale";
import { FormulaCard } from "./FormulaCard";

interface PredictTabProps {
  form: PredictPayload;
  setForm: React.Dispatch<React.SetStateAction<PredictPayload>>;
  showAdvanced: boolean;
  setShowAdvanced: React.Dispatch<React.SetStateAction<boolean>>;
  predicting: boolean;
  prediction: PredictResponse | null;
  onApplyPreset: (key: "strong" | "average" | "risk") => void;
  onPredict: (nextForm?: PredictPayload) => void;
}

const ACCENT = "#f59e0b";

function getTierAccent(tier?: string): RiskAccent {
  if (tier === "High Risk") return "rose";
  if (tier === "Medium Risk") return "amber";
  return "emerald";
}

export function PredictTab({
  form,
  setForm,
  showAdvanced,
  setShowAdvanced,
  predicting,
  prediction,
  onApplyPreset,
  onPredict,
}: PredictTabProps) {
  const [scaleMode, setScaleMode] = React.useState<"uci" | "uni">("uci");
  const accent = getTierAccent(prediction?.risk_tier);
  const pred100 = prediction ? g3ToUni100(prediction.pred_g3) : 0;

  function handleEarlyCalculate() {
    const next: PredictPayload = { ...form, scenario: "early" };
    setForm(next);
    onPredict(next);
  }

  function handleDownloadStudentReport() {
    if (!prediction) return;
    downloadCsvFile(
      "early_student_report.csv",
      ["scenario", "subject", "age", "studytime", "failures", "absences", "higher", "pred_G3_20", "pred_uni_100", "risk_pct", "risk_tier"],
      [[
        "Early Warning",
        form.subject,
        form.age,
        form.studytime,
        form.failures,
        form.absences,
        form.higher,
        prediction.pred_g3.toFixed(1),
        g3ToUni100(prediction.pred_g3).toFixed(1),
        prediction.risk_pct.toFixed(1),
        prediction.risk_tier,
      ]]
    );
  }

  return (
    <FadeContent className="space-y-6">
      <SpotlightCard
        accentColor={ACCENT}
        spotlightColor="rgba(245, 158, 11, 0.14)"
        borderSpotlightColor="rgba(245, 158, 11, 0.4)"
        className="p-5 sm:p-6"
      >
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="text-lg font-bold text-white">
              الفحص المبكر — بداية الفصل (بدون G1 و G2)
            </h2>
            <p className="mt-1 text-xs text-zinc-200">
              اضغط أحد الأمثلة الجاهزة أو غيّر القيم واضغط «احسب النتيجة الآن».
            </p>
          </div>

          <div className="flex flex-col items-start gap-2.5 lg:items-end">
            {/* Scale Toggle: UCI (0–20) vs University (0–100) */}
            <div className="inline-flex rounded-xl border border-white/15 bg-[#09090b]/85 p-1 text-[11px] font-bold">
              <button
                type="button"
                onClick={() => setScaleMode("uci")}
                className={`rounded-lg px-2.5 py-1 transition-colors ${
                  scaleMode === "uci"
                    ? "bg-amber-500/25 text-amber-200 border border-amber-500/40"
                    : "text-zinc-400 hover:text-white border border-transparent"
                }`}
              >
                مقياس UCI (0–20)
              </button>
              <button
                type="button"
                onClick={() => setScaleMode("uni")}
                className={`rounded-lg px-2.5 py-1 transition-colors ${
                  scaleMode === "uni"
                    ? "bg-amber-500/25 text-amber-200 border border-amber-500/40"
                    : "text-zinc-400 hover:text-white border border-transparent"
                }`}
              >
                مقياس جامعتنا (من 100)
              </button>
            </div>

            <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => onApplyPreset("strong")}
              className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-500/35 bg-emerald-500/15 px-3 py-1.5 text-xs font-bold text-emerald-300 transition-colors hover:bg-emerald-500/25"
            >
              <ShieldCheck className="h-3.5 w-3.5" />
              طالب متفوق
            </button>
            <button
              type="button"
              onClick={() => onApplyPreset("average")}
              className="inline-flex items-center gap-1.5 rounded-xl border border-amber-500/35 bg-amber-500/15 px-3 py-1.5 text-xs font-bold text-amber-300 transition-colors hover:bg-amber-500/25"
            >
              <AlertTriangle className="h-3.5 w-3.5" />
              طالب متوسط
            </button>
            <button
              type="button"
              onClick={() => onApplyPreset("risk")}
              className="inline-flex items-center gap-1.5 rounded-xl border border-rose-500/35 bg-rose-500/15 px-3 py-1.5 text-xs font-bold text-rose-300 transition-colors hover:bg-rose-500/25"
            >
              <AlertOctagon className="h-3.5 w-3.5" />
              طالب يحتاج مساعدة
            </button>
            </div>
          </div>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-white/10 bg-[#09090b]/85 p-3">
            <GlassSelect
              label="المادة الدراسية (Subject)"
              value={form.subject}
              options={[
                { value: "Math", label: "الرياضيات (Math)" },
                { value: "Portuguese", label: "البرتغالية (Portuguese)" },
              ]}
              onChange={(val) => setForm({ ...form, subject: val, scenario: "early" })}
            />
          </div>

          <GlassSlider
            label="عمر الطالب (Age)"
            min={15}
            max={22}
            value={form.age}
            unit=" yr"
            accentHex={ACCENT}
            onChange={(val) => setForm({ ...form, age: val, scenario: "early" })}
          />

          <GlassSlider
            label="ساعات الدراسة (1–4)"
            min={1}
            max={4}
            value={form.studytime}
            accentHex={ACCENT}
            onChange={(val) => setForm({ ...form, studytime: val, scenario: "early" })}
          />

          <GlassSlider
            label="الرسوب السابق (0–4)"
            min={0}
            max={4}
            value={form.failures}
            accentHex="#f43f5e"
            onChange={(val) => setForm({ ...form, failures: val, scenario: "early" })}
          />

          <GlassSlider
            label="أيام الغياب (Absences)"
            min={0}
            max={75}
            value={form.absences}
            accentHex="#8b5cf6"
            onChange={(val) => setForm({ ...form, absences: val, scenario: "early" })}
          />

          <div className="rounded-xl border border-white/10 bg-[#09090b]/85 p-3">
            <GlassSelect
              label="يخطط للجامعة؟"
              value={form.higher}
              options={[
                { value: "yes", label: "نعم (Yes)" },
                { value: "no", label: "لا (No)" },
              ]}
              onChange={(val) => setForm({ ...form, higher: val, scenario: "early" })}
            />
          </div>

          <div className="rounded-xl border border-white/10 bg-[#09090b]/85 p-3">
            <GlassSelect
              label="دعم مدرسي إضافي؟"
              value={form.schoolsup}
              options={[
                { value: "no", label: "لا (No)" },
                { value: "yes", label: "نعم (Yes)" },
              ]}
              onChange={(val) => setForm({ ...form, schoolsup: val, scenario: "early" })}
            />
          </div>

          <div className="flex flex-col justify-end gap-2">
            <SpecularButton
              type="button"
              variant="amber"
              onClick={handleEarlyCalculate}
              disabled={predicting}
              className="w-full"
            >
              <Calculator className="h-4 w-4" />
              {predicting ? "جاري الحساب..." : "احسب النتيجة الآن"}
            </SpecularButton>
            {prediction && (
              <button
                type="button"
                onClick={handleDownloadStudentReport}
                className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-white/10 bg-zinc-900/70 py-1.5 text-[11px] font-semibold text-zinc-300 hover:border-white/25 hover:text-white"
              >
                <Download className="h-3 w-3" />
                تنزيل تقرير الطالب CSV
              </button>
            )}
          </div>
        </div>

        <div className="mt-4">
          <GlassAccordion
            title="تفاصيل إضافية للطالب (24 قيمة افتراضية — اختياري)"
            subtitle="تعديل المدرسة أو الجنس أو الإنترنت أو تعليم الوالدين"
            open={showAdvanced}
            onToggle={() => setShowAdvanced(!showAdvanced)}
          >
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
              <GlassSelect
                label="School"
                compact
                value={form.school}
                options={[
                  { value: "GP", label: "GP" },
                  { value: "MS", label: "MS" },
                ]}
                onChange={(val) => setForm({ ...form, school: val })}
              />
              <GlassSelect
                label="Sex"
                compact
                value={form.sex}
                options={[
                  { value: "F", label: "F" },
                  { value: "M", label: "M" },
                ]}
                onChange={(val) => setForm({ ...form, sex: val })}
              />
              <GlassSelect
                label="Internet"
                compact
                value={form.internet}
                options={[
                  { value: "yes", label: "Yes" },
                  { value: "no", label: "No" },
                ]}
                onChange={(val) => setForm({ ...form, internet: val })}
              />
              <GlassNumberInput
                label="Medu (0–4)"
                compact
                min={0}
                max={4}
                value={form.Medu}
                onChange={(val) => setForm({ ...form, Medu: val })}
              />
              <GlassNumberInput
                label="Fedu (0–4)"
                compact
                min={0}
                max={4}
                value={form.Fedu}
                onChange={(val) => setForm({ ...form, Fedu: val })}
              />
              <GlassNumberInput
                label="GoOut (1–5)"
                compact
                min={1}
                max={5}
                value={form.goout}
                onChange={(val) => setForm({ ...form, goout: val })}
              />
            </div>
          </GlassAccordion>
        </div>
      </SpotlightCard>

      {/* 3 BorderBeam Result Cards */}
      {prediction && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-zinc-900/60 p-5 backdrop-blur-xl">
            <BorderBeam
              duration={6.5}
              colorFrom={accent === "rose" ? "rgba(244,63,94,0.2)" : accent === "amber" ? "rgba(245,158,11,0.2)" : "rgba(16,185,129,0.2)"}
              colorVia={accent === "rose" ? "rgba(244,63,94,0.95)" : accent === "amber" ? "rgba(245,158,11,0.95)" : "rgba(16,185,129,0.95)"}
            />
            <div className="relative z-10 flex items-center justify-between gap-4">
              <div>
                <div className="text-xs font-medium text-zinc-400">
                  {scaleMode === "uni" ? "العلامة المتوقعة (مقياس جامعتنا)" : "العلامة المتوقعة (G3)"}
                </div>
                <div dir="ltr" className="mt-2 text-right font-mono text-3xl font-bold text-white">
                  {scaleMode === "uni" ? (
                    <>
                      <CountUp to={pred100} decimals={1} separator={false} />{" "}
                      <span className="text-sm text-zinc-500">/ 100</span>
                    </>
                  ) : (
                    <>
                      <CountUp to={prediction.pred_g3} decimals={1} separator={false} />{" "}
                      <span className="text-sm text-zinc-500">/ 20</span>
                    </>
                  )}
                </div>
                <div className="mt-3 flex flex-wrap items-center gap-1.5">
                  <span
                    className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-bold ${
                      prediction.passed_pred
                        ? "border-emerald-500/35 bg-emerald-500/15 text-emerald-300"
                        : "border-rose-500/35 bg-rose-500/15 text-rose-300"
                    }`}
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    {prediction.passed_pred ? "متوقع أن ينجح" : "يحتاج مساعدة"}
                  </span>
                  {scaleMode === "uni" && (
                    <span className="rounded-full border border-white/15 bg-white/10 px-2 py-0.5 text-[11px] font-bold text-zinc-100">
                      {getUniGradeLabel(pred100)}
                    </span>
                  )}
                </div>
                {scaleMode === "uni" && (
                  <div className="mt-2 text-[11px] text-zinc-400">
                    المكافئ على UCI:{" "}
                    <span dir="ltr" className="font-mono font-semibold text-zinc-200">
                      {prediction.pred_g3.toFixed(1)} / 20
                    </span>{" "}
                    • النجاح:{" "}
                    <span dir="ltr" className="font-mono text-zinc-200">
                      {UNI_PASS_MARK}/100
                    </span>
                  </div>
                )}
              </div>
              <AnimatedCircularProgressBar
                value={scaleMode === "uni" ? pred100 : prediction.pred_g3}
                max={scaleMode === "uni" ? 100 : 20}
                decimals={1}
                accent={prediction.passed_pred ? "emerald" : "rose"}
                unitLabel={scaleMode === "uni" ? "من 100" : "G3 / 20"}
              />
            </div>
          </div>

          <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-zinc-900/60 p-5 backdrop-blur-xl">
            <BorderBeam
              duration={7}
              colorFrom={accent === "rose" ? "rgba(244,63,94,0.2)" : accent === "amber" ? "rgba(245,158,11,0.2)" : "rgba(16,185,129,0.2)"}
              colorVia={accent === "rose" ? "rgba(244,63,94,0.95)" : accent === "amber" ? "rgba(245,158,11,0.95)" : "rgba(16,185,129,0.95)"}
            />
            <div className="relative z-10 flex items-center justify-between gap-4">
              <div>
                <div className="text-xs font-medium text-zinc-400">
                  نسبة خطر الرسوب
                </div>
                <div dir="ltr" className="mt-2 text-right font-mono text-3xl font-bold text-white">
                  <CountUp to={prediction.risk_pct} decimals={1} suffix="%" />
                </div>
                <div className="mt-3">
                  <span
                    className={`inline-flex rounded-full border px-2.5 py-0.5 text-xs font-bold ${getRiskTierPillClass(
                      prediction.risk_tier
                    )}`}
                  >
                    {getSimpleRiskLabel(prediction.risk_tier)}
                  </span>
                </div>
              </div>
              <AnimatedCircularProgressBar
                value={prediction.risk_pct}
                max={100}
                decimals={1}
                suffix="%"
                accent={accent}
                unitLabel="AT-RISK"
              />
            </div>
          </div>

          <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-zinc-900/60 p-5 backdrop-blur-xl">
            <BorderBeam
              duration={7.5}
              colorFrom="rgba(245,158,11,0.18)"
              colorVia="rgba(245,158,11,0.9)"
            />
            <div className="relative z-10">
              <div className="text-xs font-medium text-zinc-400">
                توصيات مقترحة للمرشد
              </div>
              <ul className="mt-3 space-y-2 text-xs leading-relaxed text-zinc-300">
                {prediction.recommendations.map((rec, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <span
                      className={`mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full ${
                        accent === "rose"
                          ? "bg-rose-400"
                          : accent === "amber"
                          ? "bg-amber-400"
                          : "bg-emerald-400"
                      }`}
                    />
                    <span>{translateRecommendation(rec)}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      <FormulaCard
        title="القانون العام لحساب احتمال الرسوب (بداية الفصل)"
        accentHex={ACCENT}
        generalFormula="P(Fail) = 1 / (1 + e^(−z))   ,   z = b + w1·x1 + ... + wk·xk"
        arabicFormula="احتمال الرسوب = 1 ÷ (1 + العدد النيبيري e مرفوعاً لسالب مجموع النقاط الموزونة للطالب)"
        symbols={[
          { symbol: "P(Fail)", meaning: "احتمال الرسوب بين 0 و 1 (يُضرب بـ 100 كنسبة %)" },
          { symbol: "e", meaning: "العدد النيبيري الثابت ≈ 2.718" },
          { symbol: "z", meaning: "مجموع النقاط الموزونة لمدخلات الطالب" },
          { symbol: "x1..xk", meaning: "خصائص الطالب (الغياب، الرسوب، الدراسة...)" },
          { symbol: "w1..wk", meaning: "وزن وأهمية كل خاصية في التوقع" },
          { symbol: "b", meaning: "القيمة الأساسية الثابتة للمعادلة" },
        ]}
        example={
          prediction
            ? `الطالب الحالي: العلامة المتوقعة ${prediction.pred_g3.toFixed(1)}/20 ← نسبة خطر الرسوب ${prediction.risk_pct.toFixed(1)}% (دقة بداية الفصل ≈ 78.9%).`
            : "عند ارتفاع الغياب والرسوب السابق يرتفع z فتقترب نسبة الخطر من 100%."
        }
      />
    </FadeContent>
  );
}
