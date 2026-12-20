"use client";
// * ============================================================
// * Tab 4: الغيابات والجودة (/QualityIQR)
// * Owner    : Zaid Abdelkarim Al-Harahsheh (230165)
// * Features : Live Tukey IQR calculator (1.5x/3.0x), 370 shared-students card, Absences CSV uploader
// * Data Src : GET /api/overview + GET /api/insights
// * ============================================================

import React, { useState } from "react";
import {
  AlertCircle,
  Download,
  ShieldCheck,
  SlidersHorizontal,
  Upload,
} from "lucide-react";
import type { InsightsResponse, OverviewResponse } from "@/lib/api";
import { SpotlightCard } from "@/components/ui/SpotlightCard";
import { SpecularButton } from "@/components/ui/SpecularButton";
import { FadeContent } from "@/components/ui/FadeContent";
import { GlassNumberInput } from "@/components/ui/GlassControls";
import { downloadCsvFile } from "./ChartTheme";
import { FormulaCard } from "./FormulaCard";

interface QualityAbsencesTabProps {
  overview: OverviewResponse;
  insights: InsightsResponse;
}

const ACCENT = "#8b5cf6";

export function QualityAbsencesTab({
  overview,
  insights,
}: QualityAbsencesTabProps) {
  const [q1, setQ1] = useState(0);
  const [q3, setQ3] = useState(6);
  const [multiplier, setMultiplier] = useState<1.5 | 3.0>(1.5);
  const [testAbsences, setTestAbsences] = useState(18);
  const [uploadedSummary, setUploadedSummary] = useState<{
    filename: string;
    total: number;
    flagged: number;
    samples: Array<{ row: number; absences: number; status: string }>;
  } | null>(null);

  const iqr = Math.max(0, q3 - q1);
  const upperFence = Number((q3 + multiplier * iqr).toFixed(2));
  const isOutlier = testAbsences > upperFence;
  const barPct = Math.min(100, (testAbsences / Math.max(upperFence * 1.5, 1)) * 100);
  const fencePct = Math.min(100, (upperFence / Math.max(upperFence * 1.5, 1)) * 100);

  function handleUploadAbsencesCsv(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const text = String(reader.result || "");
      const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 0);
      if (lines.length < 2) return;
      const headers = lines[0].split(",").map((h) => h.trim().toLowerCase());
      const absIdx = headers.findIndex((h) => h.includes("absen"));
      if (absIdx === -1) {
        alert("الملف يجب أن يحتوي على عمود باسم absences");
        return;
      }
      const samples: Array<{ row: number; absences: number; status: string }> = [];
      let flagged = 0;
      let total = 0;
      for (let i = 1; i < lines.length; i++) {
        const cols = lines[i].split(",");
        const val = Number(cols[absIdx]);
        if (Number.isNaN(val)) continue;
        total++;
        const flag = val > upperFence;
        if (flag) flagged++;
        if (samples.length < 10) {
          samples.push({ row: i, absences: val, status: flag ? "إنذار غياب عالٍ" : "طبيعي" });
        }
      }
      setUploadedSummary({ filename: file.name, total, flagged, samples });
    };
    reader.readAsText(file);
  }

  function handleDownloadIqrCsv() {
    downloadCsvFile(
      "iqr_outliers_report.csv",
      ["attribute", "Q1", "Q3", "IQR", "upper_fence_1_5x", "outlier_count", "outlier_pct"],
      insights.outliers.map((o) => [
        o.attribute,
        o.Q1,
        o.Q3,
        o.IQR,
        o.upper_fence_1_5x,
        o.outlier_count_1_5x,
        o.outlier_pct_1_5x,
      ])
    );
  }

  return (
    <FadeContent className="space-y-6">
      {/* Interactive IQR Calculator & Absence Tester */}
      <SpotlightCard
        accentColor={ACCENT}
        spotlightColor="rgba(139, 92, 246, 0.14)"
        borderSpotlightColor="rgba(139, 92, 246, 0.42)"
        className="p-5 sm:p-6"
      >
        <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl border border-violet-500/30 bg-violet-500/15 text-violet-400">
              <SlidersHorizontal className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-base font-bold text-white">
                حاسبة الغيابات الشاذة التفاعلية (IQR Tester)
              </h2>
              <p className="text-xs text-zinc-200">
                غيّر Q1 أو Q3 أو معامل Tukey (1.5× / 3.0×) واختبر عدد أيام غياب أي طالب فوراً.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-xl border border-violet-400/40 bg-violet-500/15 px-3 py-2 text-xs font-semibold text-violet-200 hover:bg-violet-500/25">
              <Upload className="h-3.5 w-3.5" />
              فحص ملف غياب CSV
              <input
                type="file"
                accept=".csv"
                onChange={handleUploadAbsencesCsv}
                className="hidden"
              />
            </label>
            <SpecularButton
              type="button"
              variant="glass"
              onClick={handleDownloadIqrCsv}
              className="px-3 py-2 text-xs"
            >
              <Download className="h-3.5 w-3.5" />
              تنزيل تقرير IQR
            </SpecularButton>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <GlassNumberInput label="الربيع الأول Q1" compact value={q1} min={0} max={50} onChange={setQ1} />
          <GlassNumberInput label="الربيع الثالث Q3" compact value={q3} min={0} max={60} onChange={setQ3} />
          <div>
            <span className="mb-1.5 block text-xs font-medium text-zinc-300">المعامل (k)</span>
            <div className="grid grid-cols-2 gap-1.5">
              {([1.5, 3.0] as const).map((k) => (
                <button
                  key={k}
                  type="button"
                  onClick={() => setMultiplier(k)}
                  className={`rounded-xl border py-1.5 font-mono text-xs font-bold transition-colors ${
                    multiplier === k
                      ? "border-violet-400/60 bg-violet-500/25 text-violet-200"
                      : "border-white/10 bg-[#09090b]/85 text-zinc-400 hover:text-white"
                  }`}
                >
                  {k}×
                </button>
              ))}
            </div>
          </div>
          <GlassNumberInput
            label="أيام غياب طالب للاختبار"
            compact
            value={testAbsences}
            min={0}
            max={90}
            onChange={setTestAbsences}
          />
          <div className="flex flex-col justify-between rounded-xl border border-white/10 bg-[#09090b]/85 p-3">
            <div className="flex items-center justify-between text-[11px] text-zinc-400">
              <span>الحد الأعلى الطبيعي</span>
              <span dir="ltr" className="font-mono font-bold text-violet-300">
                {upperFence} days
              </span>
            </div>
            <span
              className={`mt-1.5 inline-flex items-center justify-center gap-1 rounded-lg border px-2 py-1 text-xs font-bold ${
                isOutlier
                  ? "border-rose-500/35 bg-rose-500/15 text-rose-300"
                  : "border-emerald-500/35 bg-emerald-500/15 text-emerald-300"
              }`}
            >
              {isOutlier ? <AlertCircle className="h-3.5 w-3.5" /> : <ShieldCheck className="h-3.5 w-3.5" />}
              {isOutlier ? "إنذار غياب شاذ!" : "ضمن الحد الطبيعي"}
            </span>
          </div>
        </div>

        {/* Visual Threshold Bar */}
        <div className="mt-4 rounded-xl border border-white/10 bg-[#09090b]/70 p-3">
          <div className="mb-1.5 flex items-center justify-between text-[11px] text-zinc-400">
            <span>
              IQR = <strong className="font-mono text-white">{iqr}</strong> • الحد الأعلى ={" "}
              <strong className="font-mono text-violet-300">{upperFence}</strong>
            </span>
            <span>
              الطالب الحالي: <strong className="font-mono text-white">{testAbsences}</strong> يوم
            </span>
          </div>
          <div dir="ltr" className="relative h-3 w-full overflow-hidden rounded-full bg-zinc-800">
            <div
              className="h-full rounded-full transition-all duration-300"
              style={{
                width: `${barPct}%`,
                backgroundColor: isOutlier ? "#f43f5e" : "#8b5cf6",
              }}
            />
            <div
              aria-hidden="true"
              className="absolute inset-y-0 w-0.5 bg-amber-300"
              style={{ left: `${fencePct}%` }}
            />
          </div>
        </div>

        {uploadedSummary && (
          <div className="mt-4 rounded-xl border border-violet-500/30 bg-violet-500/10 p-3 text-xs">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2 text-zinc-200">
              <span>
                الملف: <strong className="font-mono">{uploadedSummary.filename}</strong>
              </span>
              <span>
                مفحوص: <strong className="font-mono">{uploadedSummary.total}</strong> • إنذارات فوق{" "}
                {upperFence}: <strong className="font-mono text-rose-300">{uploadedSummary.flagged}</strong>
              </span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {uploadedSummary.samples.map((s) => (
                <span
                  key={s.row}
                  className={`rounded-md border px-2 py-0.5 font-mono text-[11px] ${
                    s.status.includes("إنذار")
                      ? "border-rose-500/35 bg-rose-500/15 text-rose-300"
                      : "border-emerald-500/35 bg-emerald-500/15 text-emerald-300"
                  }`}
                >
                  #{s.row}: {s.absences}d
                </span>
              ))}
            </div>
          </div>
        )}
      </SpotlightCard>

      {/* 3 Compact Quality KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <SpotlightCard spotlightColor="rgba(16,185,129,0.12)" className="p-4">
          <div className="text-xs font-semibold text-zinc-200">الطلبة المشتركون (Group Split)</div>
          <div dir="ltr" className="mt-1.5 text-right font-mono text-2xl font-bold text-emerald-300">
            {overview.kpis.shared_student_pairs}
          </div>
          <div className="text-xs text-zinc-300">فصلناهم تماماً: 0 تداخل بين التدريب والاختبار لضمان عدالة التقييم.</div>
        </SpotlightCard>
        <SpotlightCard spotlightColor="rgba(139,92,246,0.12)" className="p-4">
          <div className="text-xs font-semibold text-zinc-200">الحد الطبيعي للغياب (1.5×IQR)</div>
          <div dir="ltr" className="mt-1.5 text-right font-mono text-2xl font-bold text-violet-300">
            15 days
          </div>
          <div className="text-xs text-zinc-300">من القيم الحقيقية: Q1 = 0 و Q3 = 6 أيام.</div>
        </SpotlightCard>
        <SpotlightCard spotlightColor="rgba(244,63,94,0.12)" className="p-4">
          <div className="text-xs font-semibold text-zinc-200">حالات غياب عالٍ محفوظة</div>
          <div dir="ltr" className="mt-1.5 text-right font-mono text-2xl font-bold text-rose-300">
            54 (5.17%)
          </div>
          <div className="text-xs text-zinc-300">أبقيناها عمداً كإنذار خطر حقيقي ولم نحذفها كخطأ إدخال.</div>
        </SpotlightCard>
      </div>

      {/* Dark Glass IQR Table */}
      <div className="rounded-2xl border border-white/10 bg-zinc-900/55 p-5 backdrop-blur-xl">
        <h3 className="mb-3 text-base font-bold text-white">
          جدول القيم غير العادية (Tukey 1.5 × IQR)
        </h3>
        <div className="overflow-x-auto rounded-xl border border-white/10 bg-[#09090b]/70">
          <table className="w-full text-right text-xs">
            <thead className="border-b border-white/10 bg-zinc-900 font-bold text-zinc-300">
              <tr>
                <th className="px-4 py-2.5">Attribute</th>
                <th className="px-4 py-2.5">Q1</th>
                <th className="px-4 py-2.5">Q3</th>
                <th className="px-4 py-2.5">Upper Fence</th>
                <th className="px-4 py-2.5">Outliers</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {insights.outliers.map((o) => {
                const isAbs = o.attribute === "absences";
                return (
                  <tr
                    key={o.attribute}
                    className={isAbs ? "bg-violet-500/10" : "hover:bg-white/[0.03]"}
                  >
                    <td dir="ltr" className="px-4 py-2.5 text-right font-mono font-bold text-white">
                      {o.attribute}
                      {isAbs && (
                        <span className="mr-2 rounded-full border border-violet-400/40 bg-violet-500/20 px-2 py-0.5 font-sans text-[10px] text-violet-200">
                          الأهم
                        </span>
                      )}
                    </td>
                    <td dir="ltr" className="px-4 py-2.5 text-right font-mono text-zinc-300">{o.Q1}</td>
                    <td dir="ltr" className="px-4 py-2.5 text-right font-mono text-zinc-300">{o.Q3}</td>
                    <td dir="ltr" className="px-4 py-2.5 text-right font-mono font-bold text-violet-300">
                      {o.upper_fence_1_5x}
                    </td>
                    <td className="px-4 py-2.5">
                      <span className="inline-flex rounded-full border border-rose-500/35 bg-rose-500/15 px-2.5 py-0.5 font-mono text-[11px] font-bold text-rose-300">
                        {o.outlier_count_1_5x} ({o.outlier_pct_1_5x}%)
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      <FormulaCard
        title="القانون العام لكشف الغيابات الشاذة (قاعدة Tukey IQR)"
        accentHex={ACCENT}
        generalFormula="IQR = Q3 − Q1   |   Upper Fence = Q3 + k × IQR"
        arabicFormula="المدى الربعي = الربيع الثالث − الربيع الأول   |   الحد الأعلى الطبيعي = الربيع الثالث + (المعامل k × المدى الربعي)"
        symbols={[
          { symbol: "Q1", meaning: `الربيع الأول: 25% من الطلاب أقل منه (الحالي = ${q1})` },
          { symbol: "Q3", meaning: `الربيع الثالث: 75% من الطلاب أقل منه (الحالي = ${q3})` },
          { symbol: "IQR", meaning: `المدى الربعي = Q3 − Q1 = ${iqr}` },
          { symbol: "k", meaning: `معامل Tukey (1.5× شاذ أو 3.0× متطرف — الحالي = ${multiplier}×)` },
          { symbol: "Upper Fence", meaning: `الحد الأقصى الطبيعي (الحالي = ${upperFence} يوماً)` },
        ]}
        example={`الحساب الحالي: ${q3} + (${multiplier} × ${iqr}) = ${upperFence} يوماً ← الطالب ذو ${testAbsences} يوم غياب حالته: ${isOutlier ? "إنذار غياب شاذ!" : "ضمن الحد الطبيعي"}.`}
      />
    </FadeContent>
  );
}
