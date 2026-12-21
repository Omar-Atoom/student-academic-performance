"use client";
// * ============================================================
// * Tab 1: البيانات والمواد (/Subjects)
// * Owner    : Ali Hasan Atoom (242038)
// * Features : Math/Portuguese checkboxes, separate Pass-Mark sliders, 33 UCI table & CSV export
// * Data Src : GET /api/overview + GET /api/insights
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
  ReferenceLine,
} from "recharts";
import { BookOpen, Database, Download, Search, SlidersHorizontal } from "lucide-react";
import type { InsightsResponse, OverviewResponse } from "@/lib/api";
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

interface SubjectsTabProps {
  overview: OverviewResponse;
  insights: InsightsResponse;
  initialSubject?: "both" | "math" | "portuguese";
}

const ACCENT = "#38bdf8";

export function SubjectsTab({
  overview,
  insights,
  initialSubject = "both",
}: SubjectsTabProps) {
  const [includeMath, setIncludeMath] = useState(
    initialSubject === "both" || initialSubject === "math"
  );
  const [includePor, setIncludePor] = useState(
    initialSubject === "both" || initialSubject === "portuguese"
  );
  const [mathPassMark, setMathPassMark] = useState(10);
  const [porPassMark, setPorPassMark] = useState(10);
  const [attrSearch, setAttrSearch] = useState("");

  // Separate live calculation for EACH subject + combined
  const stats = useMemo(() => {
    let mathTotal = 0;
    let mathPass = 0;
    let porTotal = 0;
    let porPass = 0;

    for (const row of overview.charts.grade_distribution) {
      mathTotal += row.math;
      porTotal += row.portuguese;
      if (row.grade >= mathPassMark) mathPass += row.math;
      if (row.grade >= porPassMark) porPass += row.portuguese;
    }

    const total = (includeMath ? mathTotal : 0) + (includePor ? porTotal : 0);
    const passed = (includeMath ? mathPass : 0) + (includePor ? porPass : 0);
    const mathRate = mathTotal > 0 ? (mathPass / mathTotal) * 100 : 0;
    const porRate = porTotal > 0 ? (porPass / porTotal) * 100 : 0;
    const combinedRate = total > 0 ? (passed / total) * 100 : 0;

    return { mathTotal, mathPass, mathRate, porTotal, porPass, porRate, total, passed, combinedRate };
  }, [overview.charts.grade_distribution, includeMath, includePor, mathPassMark, porPassMark]);

  function handleDownloadCsv() {
    const rows = overview.charts.grade_distribution.map((r) => [
      r.grade,
      includeMath ? r.math : 0,
      includeMath ? (r.grade >= mathPassMark ? "Pass" : "Fail") : "Excluded",
      includePor ? r.portuguese : 0,
      includePor ? (r.grade >= porPassMark ? "Pass" : "Fail") : "Excluded",
    ]);
    downloadCsvFile(
      `grades_math${mathPassMark}_por${porPassMark}.csv`,
      ["grade_G3", "math_count", "math_status", "portuguese_count", "portuguese_status"],
      rows
    );
  }

  const filteredAttrs = useMemo(
    () =>
      insights.taxonomy.filter(
        (t) =>
          t.attribute.toLowerCase().includes(attrSearch.toLowerCase()) ||
          t.ch02_type.toLowerCase().includes(attrSearch.toLowerCase()) ||
          t.description.toLowerCase().includes(attrSearch.toLowerCase())
      ),
    [insights.taxonomy, attrSearch]
  );

  return (
    <FadeContent className="space-y-5">
      {/* Interactive Controls with SEPARATE Pass Mark Input for EACH Subject */}
      <SpotlightCard
        accentColor={ACCENT}
        spotlightColor="rgba(56, 189, 248, 0.14)"
        borderSpotlightColor="rgba(56, 189, 248, 0.4)"
        className="p-5"
      >
        <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl border border-sky-400/40 bg-sky-500/20 text-sky-300">
              <SlidersHorizontal className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-base font-bold text-white">
                البيانات والمواد — محاكي نسبة النجاح لكل مادة
              </h2>
              <p className="text-xs text-zinc-200">
                اختر المواد الدراسية وأدخل علامة نجاح مستقلة لكل مادة (Math و Portuguese).
              </p>
            </div>
          </div>

          <SpecularButton
            type="button"
            variant="sky"
            onClick={handleDownloadCsv}
            className="text-xs"
          >
            <Download className="h-3.5 w-3.5" />
            تنزيل جدول التوزيع CSV
          </SpecularButton>
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {/* Math Independent Control */}
          <div className="space-y-2.5 rounded-xl border border-sky-500/25 bg-[#0F1117]/85 p-3.5">
            <div className="flex items-center justify-between gap-2">
              <GlassCheckbox
                label="تضمين الرياضيات (Math — 395 طالب)"
                checked={includeMath}
                onChange={(v) => {
                  if (!v && !includePor) return;
                  setIncludeMath(v);
                }}
                accentHex="#38bdf8"
              />
              <span dir="ltr" className="font-mono text-sm font-bold text-sky-300">
                {stats.mathRate.toFixed(1)}% ({stats.mathPass}/{stats.mathTotal})
              </span>
            </div>
            <GlassSlider
              label="علامة نجاح الرياضيات (Math Pass Mark)"
              min={5}
              max={16}
              value={mathPassMark}
              unit=" / 20"
              accentHex="#38bdf8"
              onChange={setMathPassMark}
            />
          </div>

          {/* Portuguese Independent Control */}
          <div className="space-y-2.5 rounded-xl border border-emerald-500/25 bg-[#0F1117]/85 p-3.5">
            <div className="flex items-center justify-between gap-2">
              <GlassCheckbox
                label="تضمين البرتغالية (Portuguese — 649 طالب)"
                checked={includePor}
                onChange={(v) => {
                  if (!v && !includeMath) return;
                  setIncludePor(v);
                }}
                accentHex="#34d399"
              />
              <span dir="ltr" className="font-mono text-sm font-bold text-emerald-300">
                {stats.porRate.toFixed(1)}% ({stats.porPass}/{stats.porTotal})
              </span>
            </div>
            <GlassSlider
              label="علامة نجاح البرتغالية (Portuguese Pass Mark)"
              min={5}
              max={16}
              value={porPassMark}
              unit=" / 20"
              accentHex="#34d399"
              onChange={setPorPassMark}
            />
          </div>
        </div>
      </SpotlightCard>

      {/* 3 Compact Live KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <SpotlightCard className="p-4">
          <div className="text-xs font-semibold text-zinc-200">إجمالي الطلاب المختارين</div>
          <div dir="ltr" className="mt-1.5 text-right font-mono text-2xl font-bold text-white">
            {stats.total.toLocaleString()}
          </div>
          <div className="text-xs text-zinc-300">0 قيم مفقودة • 33 خاصية</div>
        </SpotlightCard>
        <SpotlightCard className="p-4">
          <div className="text-xs font-semibold text-zinc-200">إجمالي الناجحين</div>
          <div dir="ltr" className="mt-1.5 text-right font-mono text-2xl font-bold text-emerald-300">
            {stats.passed.toLocaleString()}
          </div>
          <div className="text-xs text-zinc-300">
            {[
              includeMath ? `Math ≥ ${mathPassMark}` : null,
              includePor ? `Portuguese ≥ ${porPassMark}` : null,
            ]
              .filter(Boolean)
              .join(" • ")}
          </div>
        </SpotlightCard>
        <SpotlightCard accentColor={ACCENT} className="p-4">
          <div className="text-xs font-semibold text-zinc-200">نسبة النجاح المدمجة (%)</div>
          <div dir="ltr" className="mt-1.5 text-right font-mono text-2xl font-bold text-sky-300">
            {stats.combinedRate.toFixed(1)}%
          </div>
          <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-zinc-800">
            <div
              className="h-full rounded-full bg-sky-400 transition-all duration-300"
              style={{ width: `${stats.combinedRate}%` }}
            />
          </div>
        </SpotlightCard>
      </div>

      {/* Distribution Chart with BOTH Reference Lines */}
      <div className="rounded-2xl border border-white/15 bg-[#161922]/85 p-5 backdrop-blur-xl">
        <div className="mb-3 flex items-center gap-2">
          <BookOpen className="h-4 w-4 text-sky-400" />
          <h3 className="text-base font-bold text-white">
            توزيع العلامات النهائية (G3 من 0 إلى 20)
          </h3>
        </div>
        <div dir="ltr" className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={overview.charts.grade_distribution}
              margin={{ top: 24, right: 16, left: 0, bottom: 4 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke={CHART_GRID_STROKE} vertical={false} />
              <XAxis dataKey="grade" tick={CHART_AXIS_TICK} axisLine={CHART_AXIS_LINE} tickLine={false} />
              <YAxis tick={CHART_AXIS_TICK} axisLine={false} tickLine={false} />
              <Tooltip
                cursor={{ fill: "rgba(255,255,255,0.05)" }}
                content={<DarkChartTooltip labelPrefix="العلامة G3: " />}
              />
              <Legend wrapperStyle={{ fontSize: "12px", color: "#e4e4e7" }} />
              {includeMath && (
                <ReferenceLine
                  x={mathPassMark}
                  stroke="#38bdf8"
                  strokeWidth={2}
                  strokeDasharray="4 4"
                  label={{
                    value: `Math (${mathPassMark})`,
                    position: "top",
                    fill: "#7dd3fc",
                    fontSize: 11,
                    fontWeight: 700,
                  }}
                />
              )}
              {includePor && (
                <ReferenceLine
                  x={porPassMark}
                  stroke="#34d399"
                  strokeWidth={2}
                  strokeDasharray="4 4"
                  label={{
                    value: `Por (${porPassMark})`,
                    position: "insideTopRight",
                    fill: "#6ee7b7",
                    fontSize: 11,
                    fontWeight: 700,
                  }}
                />
              )}
              {includeMath && (
                <Bar isAnimationActive={false} dataKey="math" name="Math" fill="#38bdf8" radius={[4, 4, 0, 0]} />
              )}
              {includePor && (
                <Bar isAnimationActive={false} dataKey="portuguese" name="Portuguese" fill="#34d399" radius={[4, 4, 0, 0]} />
              )}
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Directly Visible Compact 33 UCI Attributes Table */}
      <div className="rounded-2xl border border-white/15 bg-[#161922]/85 p-5 backdrop-blur-xl">
        <div className="mb-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2">
            <Database className="h-4 w-4 text-sky-400" />
            <div>
              <h3 className="text-sm font-bold text-white sm:text-base">
                جدول بيانات الموارد — جميع الخصائص الـ 33 (UCI Attributes)
              </h3>
              <p className="text-xs text-zinc-300">
                يوضح نوع كل خاصية وقيمها ووصفها في ملف البيانات.
              </p>
            </div>
          </div>
          <div className="relative w-full sm:w-64">
            <Search className="pointer-events-none absolute right-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-zinc-400" />
            <input
              type="text"
              placeholder="ابحث باسم الخاصية أو النوع..."
              value={attrSearch}
              onChange={(e) => setAttrSearch(e.target.value)}
              className="w-full rounded-xl border border-white/15 bg-[#0F1117] py-1.5 pr-8 pl-3 text-xs text-white placeholder-zinc-400 focus:border-sky-400 focus:outline-none"
            />
          </div>
        </div>

        <div className="max-h-60 overflow-auto rounded-xl border border-white/15 bg-[#0F1117]/90">
          <table className="w-full text-right text-xs">
            <thead className="sticky top-0 z-10 border-b border-white/15 bg-[#1a1e2a] font-bold text-zinc-100">
              <tr>
                <th className="px-3 py-2.5">Attribute</th>
                <th className="px-3 py-2.5">Type</th>
                <th className="px-3 py-2.5">Domain</th>
                <th className="px-3 py-2.5">Description</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/10">
              {filteredAttrs.map((t) => (
                <tr key={t.attribute} className="hover:bg-white/[0.04]">
                  <td dir="ltr" className="px-3 py-2 text-right font-mono font-bold text-sky-300">
                    {t.attribute}
                  </td>
                  <td className="px-3 py-2 text-zinc-200">{t.ch02_type}</td>
                  <td dir="ltr" className="px-3 py-2 text-right font-mono text-[11px] text-zinc-300">
                    {t.domain}
                  </td>
                  <td className="px-3 py-2 text-zinc-200">{t.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Compact General Formula Card */}
      <FormulaCard
        title="القانون العام لحساب نسبة نجاح المادة"
        accentHex={ACCENT}
        generalFormula="Subject Pass Rate (%) = (N_pass(s, t) / N(s)) × 100"
        arabicFormula="نسبة نجاح المادة (%) = (عدد الطلاب الحاصلين على علامة النجاح t فأكثر ÷ إجمالي طلاب المادة) × 100"
        symbols={[
          { symbol: "s", meaning: "المادة الدراسية (Math أو Portuguese)" },
          { symbol: "t", meaning: "علامة النجاح المحددة لكل مادة" },
          { symbol: "N_pass(s, t)", meaning: "عدد الطلاب الذين علامتهم G3 ≥ t" },
          { symbol: "N(s)", meaning: "إجمالي طلاب المادة المختارة" },
        ]}
        example={`Math (≥ ${mathPassMark}): (${stats.mathPass} ÷ ${stats.mathTotal}) × 100 = ${stats.mathRate.toFixed(1)}%   |   Portuguese (≥ ${porPassMark}): (${stats.porPass} ÷ ${stats.porTotal}) × 100 = ${stats.porRate.toFixed(1)}%.`}
      />
    </FadeContent>
  );
}
