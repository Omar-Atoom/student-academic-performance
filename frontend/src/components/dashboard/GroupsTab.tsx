"use client";
// * ============================================================
// * Tab 5: مجموعات الطلبة (/StudentGroups)
// * Owner    : Kareem Fawzi Zureiqat (231583)
// * Features : Live K-Means 4-group Euclidean classifier, Apriori Min-Lift filter & CSV export
// * Data Src : GET /api/insights
// * ============================================================

import React, { useMemo, useState } from "react";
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
import { Download, Layers, SlidersHorizontal, Sparkles } from "lucide-react";
import type { InsightsResponse } from "@/lib/api";
import { SpotlightCard } from "@/components/ui/SpotlightCard";
import { SpecularButton } from "@/components/ui/SpecularButton";
import { FadeContent } from "@/components/ui/FadeContent";
import { GlassCheckbox, GlassSlider } from "@/components/ui/GlassControls";
import {
  CHART_AXIS_LINE,
  CHART_AXIS_TICK,
  CHART_GRID_STROKE,
  DarkChartTooltip,
  downloadCsvFile,
} from "./ChartTheme";
import { FormulaCard } from "./FormulaCard";

interface GroupsTabProps {
  insights: InsightsResponse;
}

const ACCENT = "#3b82f6";

const ARABIC_GROUPS = [
  "المجموعة 1: المتفوقون",
  "المجموعة 2: المتوسطون",
  "المجموعة 3: المشتتون والغياب",
  "المجموعة 4: الخطر العالي",
];

// Real centroid averages from kmeans_personas.json (studytime, failures, absences, mean_G3)
const CENTROIDS = [
  { studytime: 2.14, failures: 0.05, absences: 3.53, g3: 13.2 },
  { studytime: 2.05, failures: 0.1, absences: 3.74, g3: 11.25 },
  { studytime: 1.69, failures: 0.17, absences: 7.57, g3: 10.73 },
  { studytime: 1.53, failures: 1.93, absences: 4.66, g3: 6.02 },
];

function translateCond(text: string): string {
  return text
    .replaceAll("failures>=1", "رسوب سابق ≥ 1")
    .replaceAll("subject=Math", "رياضيات")
    .replaceAll("romantic=yes", "علاقة اجتماعية")
    .replaceAll("goout_high", "خروج كثير")
    .replaceAll("studytime<=1", "دراسة قليلة جداً")
    .replaceAll("studytime=2", "دراسة متوسطة")
    .replaceAll("absences<10", "غياب أقل من 10")
    .replaceAll("alcohol_high", "سلوك غير منضبط")
    .replaceAll("parent_edu_low", "تعليم والدين منخفض")
    .replaceAll("higher_ed=no", "لا يريد الجامعة")
    .replaceAll(" AND ", " + ");
}

export function GroupsTab({ insights }: GroupsTabProps) {
  // Interactive K-Means Student Classifier
  const [studytime, setStudytime] = useState(2);
  const [failures, setFailures] = useState(1);
  const [absences, setAbsences] = useState(6);
  const [g3, setG3] = useState(8);

  // Interactive Risk Patterns Filters
  const [minLift, setMinLift] = useState(2.0);
  const [onlyFailures, setOnlyFailures] = useState(false);
  const [onlyMath, setOnlyMath] = useState(false);

  const matchResult = useMemo(() => {
    const dists = CENTROIDS.map((c, idx) => {
      const dStudy = (studytime - c.studytime) / 3;
      const dFail = (failures - c.failures) / 3;
      const dAbs = (absences - c.absences) / 25;
      const dG3 = (g3 - c.g3) / 14;
      const d = Math.sqrt(dStudy ** 2 + dFail ** 2 + dAbs ** 2 + dG3 ** 2);
      return { idx, distance: d };
    });
    const best = dists.reduce((a, b) => (a.distance <= b.distance ? a : b));
    const invSums = dists.reduce((acc, x) => acc + 1 / (x.distance + 0.15), 0);
    const proximities = dists.map((x) => ({
      idx: x.idx,
      distance: x.distance,
      pct: Math.round(((1 / (x.distance + 0.15)) / invSums) * 100),
    }));
    return { bestIdx: best.idx, proximities };
  }, [studytime, failures, absences, g3]);

  const filteredRules = useMemo(() => {
    return insights.rules.filter((r) => {
      if (r.lift < minLift) return false;
      if (onlyFailures && !r.antecedent.includes("failures")) return false;
      if (onlyMath && !r.antecedent.includes("Math")) return false;
      return true;
    });
  }, [insights.rules, minLift, onlyFailures, onlyMath]);

  const chartData = insights.personas.map((p, idx) => ({
    ...p,
    label: `G${idx + 1}`,
  }));

  function handleDownloadRules() {
    downloadCsvFile(
      "filtered_risk_rules.csv",
      ["antecedent", "consequent", "support", "confidence", "lift"],
      filteredRules.map((r) => [r.antecedent, r.consequent, r.support, r.confidence, r.lift])
    );
  }

  return (
    <FadeContent className="space-y-6">
      {/* Interactive K-Means Student Classifier */}
      <SpotlightCard
        accentColor={ACCENT}
        spotlightColor="rgba(59, 130, 246, 0.14)"
        borderSpotlightColor="rgba(59, 130, 246, 0.42)"
        className="p-5 sm:p-6"
      >
        <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl border border-blue-500/30 bg-blue-500/15 text-blue-400">
              <SlidersHorizontal className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-base font-bold text-white">
                مصنّف مجموعات الطلبة التفاعلي (K-Means Classifier)
              </h2>
              <p className="text-xs text-zinc-200">
                حرّك قيم الطالب لترى لأي مجموعة من الـ 4 ينتمي عبر المسافة الإقليدية فوراً.
              </p>
            </div>
          </div>

          <span
            className={`inline-flex items-center rounded-full border px-3 py-1 text-xs font-bold ${
              matchResult.bestIdx === 3
                ? "border-rose-500/35 bg-rose-500/15 text-rose-300"
                : "border-blue-500/35 bg-blue-500/15 text-blue-300"
            }`}
          >
            الأقرب: {ARABIC_GROUPS[matchResult.bestIdx]}
          </span>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <GlassSlider label="ساعات الدراسة (1–4)" min={1} max={4} value={studytime} accentHex={ACCENT} onChange={setStudytime} />
          <GlassSlider label="الرسوب السابق (0–3)" min={0} max={3} value={failures} accentHex="#f43f5e" onChange={setFailures} />
          <GlassSlider label="أيام الغياب (0–30)" min={0} max={30} value={absences} accentHex="#8b5cf6" onChange={setAbsences} />
          <GlassSlider label="العلامة G3 (0–20)" min={0} max={20} value={g3} accentHex="#10b981" onChange={setG3} />
        </div>

        {/* Live Proximity Bars */}
        <div className="mt-4 grid grid-cols-2 gap-3 lg:grid-cols-4">
          {matchResult.proximities.map((pr) => {
            const active = pr.idx === matchResult.bestIdx;
            const isDanger = pr.idx === 3;
            return (
              <div
                key={pr.idx}
                className="rounded-xl border p-3 transition-colors"
                style={{
                  borderColor: active
                    ? isDanger
                      ? "rgba(244,63,94,0.6)"
                      : "rgba(59,130,246,0.6)"
                    : "rgba(255,255,255,0.08)",
                  backgroundColor: active
                    ? isDanger
                      ? "rgba(244,63,94,0.12)"
                      : "rgba(59,130,246,0.12)"
                    : "rgba(9,9,11,0.7)",
                }}
              >
                <div className="flex items-center justify-between text-[11px]">
                  <span className="font-bold text-zinc-200">{ARABIC_GROUPS[pr.idx]}</span>
                  <span dir="ltr" className="font-mono font-bold text-white">
                    {pr.pct}%
                  </span>
                </div>
                <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-zinc-800">
                  <div
                    className="h-full rounded-full transition-all duration-300"
                    style={{
                      width: `${pr.pct}%`,
                      backgroundColor: isDanger ? "#f43f5e" : "#3b82f6",
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </SpotlightCard>

      {/* Chart + 4 Group Cards */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-white/10 bg-zinc-900/55 p-5 backdrop-blur-xl">
          <div className="mb-3 flex items-center gap-2">
            <Layers className="h-4 w-4 text-blue-400" />
            <h3 className="text-base font-bold text-white">
              مقارنة المجموعات الأربع (معدل G3 مقابل نسبة الرسوب)
            </h3>
          </div>
          <div dir="ltr" className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke={CHART_GRID_STROKE} vertical={false} />
                <XAxis dataKey="label" tick={CHART_AXIS_TICK} axisLine={CHART_AXIS_LINE} tickLine={false} />
                <YAxis tick={CHART_AXIS_TICK} axisLine={false} tickLine={false} />
                <Tooltip cursor={{ fill: "rgba(255,255,255,0.04)" }} content={<DarkChartTooltip />} />
                <Legend wrapperStyle={{ fontSize: "12px", color: "#a1a1aa" }} />
                <Bar isAnimationActive={false} dataKey="mean_G3" name="Mean G3" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar isAnimationActive={false} dataKey="fail_rate_pct" name="Fail %" fill="#f43f5e" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="space-y-3 rounded-2xl border border-white/10 bg-zinc-900/55 p-5 backdrop-blur-xl">
          <h3 className="text-base font-bold text-white">بطاقات المجموعات الأربع</h3>
          {insights.personas.map((p, idx) => {
            const active = idx === matchResult.bestIdx;
            const highFail = p.fail_rate_pct >= 35;
            return (
              <div
                key={p.persona_label}
                className="rounded-xl border p-3.5 transition-colors"
                style={{
                  borderColor: active
                    ? highFail
                      ? "rgba(244,63,94,0.65)"
                      : "rgba(59,130,246,0.65)"
                    : "rgba(255,255,255,0.08)",
                  backgroundColor: active
                    ? highFail
                      ? "rgba(244,63,94,0.12)"
                      : "rgba(59,130,246,0.12)"
                    : "rgba(9,9,11,0.65)",
                }}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-bold text-white">{ARABIC_GROUPS[idx]}</span>
                  <span
                    className={`rounded-full border px-2.5 py-0.5 font-mono text-[11px] font-bold ${
                      highFail
                        ? "border-rose-500/35 bg-rose-500/15 text-rose-300"
                        : "border-emerald-500/35 bg-emerald-500/15 text-emerald-300"
                    }`}
                  >
                    رسوب {p.fail_rate_pct}%
                  </span>
                </div>
                <div className="mt-1.5 flex flex-wrap gap-4 font-mono text-[11px] text-zinc-400">
                  <span>العدد: <strong className="text-zinc-200">{p.count}</strong> ({p.pct_of_total}%)</span>
                  <span>المعدل: <strong className="text-blue-300">{p.mean_G3}</strong> / 20</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Interactive Risk Rules Filter & Table */}
      <div className="rounded-2xl border border-white/10 bg-zinc-900/55 p-5 backdrop-blur-xl">
        <div className="mb-4 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-blue-400" />
            <h3 className="text-base font-bold text-white">
              أنماط الخطر التفاعلية (قواعد إذا ← فإن)
            </h3>
          </div>
          <div className="flex flex-wrap items-center gap-2.5">
            <GlassCheckbox label="رسوب سابق فقط" checked={onlyFailures} onChange={setOnlyFailures} accentHex={ACCENT} />
            <GlassCheckbox label="الرياضيات فقط" checked={onlyMath} onChange={setOnlyMath} accentHex={ACCENT} />
            <SpecularButton type="button" variant="blue" onClick={handleDownloadRules} className="px-3 py-1.5 text-xs">
              <Download className="h-3.5 w-3.5" />
              تنزيل القواعد CSV
            </SpecularButton>
          </div>
        </div>

        <div className="mb-4 max-w-sm">
          <GlassSlider
            label="الحد الأدنى لمضاعف الخطر (Min Lift)"
            min={1.5}
            max={2.8}
            step={0.1}
            value={minLift}
            unit="×"
            accentHex={ACCENT}
            onChange={setMinLift}
          />
        </div>

        <div className="overflow-x-auto rounded-xl border border-white/10 bg-[#09090b]/70">
          <table className="w-full text-right text-xs">
            <thead className="border-b border-white/10 bg-zinc-900 font-bold text-zinc-300">
              <tr>
                <th className="px-4 py-2.5">إذا كان لدى الطالب</th>
                <th className="px-4 py-2.5">النتيجة</th>
                <th className="px-4 py-2.5">الشيوع</th>
                <th className="px-4 py-2.5">الثقة</th>
                <th className="px-4 py-2.5">مضاعف الخطر (Lift)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {filteredRules.map((r, i) => (
                <tr key={i} className="hover:bg-white/[0.03]">
                  <td className="px-4 py-2.5 font-semibold text-zinc-200">{translateCond(r.antecedent)}</td>
                  <td className="px-4 py-2.5">
                    <span className="rounded-full border border-rose-500/35 bg-rose-500/15 px-2.5 py-0.5 text-[11px] font-bold text-rose-300">
                      احتمال رسوب
                    </span>
                  </td>
                  <td dir="ltr" className="px-4 py-2.5 text-right font-mono text-zinc-300">{(r.support * 100).toFixed(1)}%</td>
                  <td dir="ltr" className="px-4 py-2.5 text-right font-mono text-zinc-300">{(r.confidence * 100).toFixed(1)}%</td>
                  <td dir="ltr" className="px-4 py-2.5 text-right font-mono font-bold text-blue-300">{r.lift.toFixed(2)}×</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <FormulaCard
        title="القانون العام لتجميع الطلبة ومضاعف الخطر (K-Means & Lift)"
        accentHex={ACCENT}
        generalFormula="d(x, c) = √( Σ (x_i − c_i)² )   |   Lift(A → B) = Confidence(A → B) / P(B)"
        arabicFormula="المسافة للمجموعة = الجذر التربيعي لمجموع مربعات الفروق   |   مضاعف الخطر = نسبة الرسوب في النمط ÷ النسبة العامة"
        symbols={[
          { symbol: "x_i", meaning: "قيمة خاصية الطالب (الدراسة، الرسوب، الغياب، G3)" },
          { symbol: "c_i", meaning: "متوسط الخاصية في مركز المجموعة (Centroid)" },
          { symbol: "d(x,c)", meaning: "المسافة الإقليدية (الأقصر تحدد المجموعة الأقرب)" },
          { symbol: "Confidence", meaning: "نسبة الرسوب داخل النمط (62.6% لرسوب سابق + رياضيات)" },
          { symbol: "P(B)", meaning: "نسبة الرسوب العامة بين كل الطلاب (22.0%)" },
          { symbol: "Lift", meaning: "عدد أضعاف الخطر مقارنة بالطالب العادي" },
        ]}
        example="مضاعف الخطر لنمط (رسوب سابق + رياضيات) = 62.6% ÷ 22.0% ≈ 2.84× (قرابة 3 أضعاف الخطر العادي!)."
      />
    </FadeContent>
  );
}
