"use client";
// * ============================================================
// * Tab 2: أسباب الرسوب (/RiskFactors)
// * Owner    : Obada Abdullah Al-Raoush (230762)
// * Features : Interactive failures/study/higher-ed simulator, 3 key takeaways & CSV export
// * Data Src : GET /api/overview
// * ============================================================

import React, { useState } from "react";
import {
  BarChart,
  Bar,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { AlertTriangle, Download, SlidersHorizontal, TrendingUp } from "lucide-react";
import type { OverviewResponse } from "@/lib/api";
import { SpotlightCard } from "@/components/ui/SpotlightCard";
import { SpecularButton } from "@/components/ui/SpecularButton";
import { FadeContent } from "@/components/ui/FadeContent";
import { GlassCheckbox } from "@/components/ui/GlassControls";
import {
  CHART_AXIS_LINE,
  CHART_AXIS_TICK,
  CHART_GRID_STROKE,
  DarkChartTooltip,
  downloadCsvFile,
} from "./ChartTheme";
import { FormulaCard } from "./FormulaCard";

interface RiskFactorsTabProps {
  overview: OverviewResponse;
}

const ACCENT = "#fb7185";

export function RiskFactorsTab({ overview }: RiskFactorsTabProps) {
  const [selectedFailuresIdx, setSelectedFailuresIdx] = useState(1);
  const [selectedStudyIdx, setSelectedStudyIdx] = useState(1);
  const [wantsHigher, setWantsHigher] = useState(true);

  const failRow =
    overview.charts.failure_by_prior[selectedFailuresIdx] ??
    overview.charts.failure_by_prior[0];
  const studyRow =
    overview.charts.study_vs_g3[selectedStudyIdx] ??
    overview.charts.study_vs_g3[0];
  const avgGrade = wantsHigher ? studyRow.wants_higher_yes : studyRow.wants_higher_no;

  function handleDownloadCsv() {
    downloadCsvFile(
      "risk_factors_summary.csv",
      ["category", "label", "value_pct_or_grade", "students"],
      [
        ...overview.charts.failure_by_prior.map((r) => [
          "prior_failures",
          r.failures,
          r.fail_rate_pct,
          r.students,
        ]),
        ...overview.charts.study_vs_g3.map((r) => [
          "study_time_higher_yes",
          r.studytime,
          r.wants_higher_yes,
          "",
        ]),
        ...overview.charts.study_vs_g3.map((r) => [
          "study_time_higher_no",
          r.studytime,
          r.wants_higher_no,
          "",
        ]),
      ]
    );
  }

  return (
    <FadeContent className="space-y-5">
      {/* Interactive Simulator Panel */}
      <SpotlightCard
        accentColor={ACCENT}
        spotlightColor="rgba(244, 63, 94, 0.14)"
        borderSpotlightColor="rgba(244, 63, 94, 0.4)"
        className="p-5"
      >
        <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl border border-rose-400/40 bg-rose-500/20 text-rose-300">
              <SlidersHorizontal className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-base font-bold text-white">
                أسباب الرسوب — محاكي تأثير الرسوب السابق والدراسة
              </h2>
              <p className="text-xs text-zinc-200">
                اختر عدد مرات الرسوب السابق وساعات الدراسة لتضيء الفئة المطابقة وتظهر نسبتها ومعدلها مباشرةً.
              </p>
            </div>
          </div>

          <SpecularButton
            type="button"
            variant="rose"
            onClick={handleDownloadCsv}
            className="text-xs"
          >
            <Download className="h-3.5 w-3.5" />
            تنزيل ملخص العوامل CSV
          </SpecularButton>
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <div className="rounded-xl border border-white/15 bg-[#0F1117]/85 p-3">
            <div className="mb-2 text-xs font-semibold text-zinc-200">
              عدد مرات الرسوب السابق
            </div>
            <div className="grid grid-cols-4 gap-1.5">
              {overview.charts.failure_by_prior.map((item, idx) => {
                const active = idx === selectedFailuresIdx;
                return (
                  <button
                    key={item.failures}
                    type="button"
                    onClick={() => setSelectedFailuresIdx(idx)}
                    className={`rounded-lg border py-1.5 font-mono text-xs font-bold transition-colors ${
                      active
                        ? "border-rose-400/70 bg-rose-500/30 text-white"
                        : "border-white/15 bg-zinc-900/70 text-zinc-300 hover:text-white"
                    }`}
                  >
                    {idx}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="rounded-xl border border-white/15 bg-[#0F1117]/85 p-3">
            <div className="mb-2 text-xs font-semibold text-zinc-200">
              ساعات الدراسة الأسبوعية
            </div>
            <div className="grid grid-cols-4 gap-1.5">
              {overview.charts.study_vs_g3.map((item, idx) => {
                const active = idx === selectedStudyIdx;
                return (
                  <button
                    key={item.studytime}
                    type="button"
                    dir="ltr"
                    onClick={() => setSelectedStudyIdx(idx)}
                    className={`rounded-lg border py-1.5 font-mono text-[11px] font-bold transition-colors ${
                      active
                        ? "border-emerald-400/70 bg-emerald-500/30 text-white"
                        : "border-white/15 bg-zinc-900/70 text-zinc-300 hover:text-white"
                    }`}
                  >
                    {item.studytime}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="flex items-center justify-center rounded-xl border border-white/15 bg-[#0F1117]/85 p-3">
            <GlassCheckbox
              label="يخطط الطالب لإكمال الجامعة (Higher Ed)"
              checked={wantsHigher}
              onChange={setWantsHigher}
              accentHex="#34d399"
            />
          </div>
        </div>
      </SpotlightCard>

      {/* Restored 3 Explanatory Takeaway Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/10 p-4">
          <div className="text-xs font-bold text-emerald-200">بدون رسوب سابق (0)</div>
          <div dir="ltr" className="mt-1 text-right font-mono text-2xl font-bold text-emerald-300">
            15.0%
          </div>
          <div className="mt-1 text-xs text-zinc-200">
            نسبة الرسوب منخفضة (861 طالباً وضعهم مطمئن).
          </div>
        </div>

        <div className="rounded-2xl border border-amber-500/30 bg-amber-500/10 p-4">
          <div className="text-xs font-bold text-amber-200">رسوب سابق واحد (1)</div>
          <div dir="ltr" className="mt-1 text-right font-mono text-2xl font-bold text-amber-300">
            48.3%
          </div>
          <div className="mt-1 text-xs text-zinc-200">
            يقفز خطر الرسوب أكثر من 3 أضعاف عند أول رسوب!
          </div>
        </div>

        <div className="rounded-2xl border border-rose-500/35 bg-rose-500/10 p-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-rose-200">رسوب سابق (2–3 مرات)</span>
            <TrendingUp className="h-4 w-4 text-rose-300" />
          </div>
          <div dir="ltr" className="mt-1 text-right font-mono text-2xl font-bold text-rose-300">
            67% – 70%
          </div>
          <div className="mt-1 text-xs text-zinc-200">
            أعلى فئة خطورة وتحتاج تدخلاً ومتابعة عاجلة.
          </div>
        </div>
      </div>

      {/* 2 Live Simulation Output Readouts */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <SpotlightCard accentColor={ACCENT} className="p-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-zinc-200">
              نسبة الرسوب للفئة المختارة ({failRow.failures})
            </span>
            <span className="font-mono text-xs text-zinc-300">{failRow.students} طالب</span>
          </div>
          <div dir="ltr" className="mt-2 text-right font-mono text-3xl font-bold text-rose-300">
            {failRow.fail_rate_pct}%
          </div>
          <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-zinc-800">
            <div
              className="h-full rounded-full bg-rose-500 transition-all duration-300"
              style={{ width: `${failRow.fail_rate_pct}%` }}
            />
          </div>
        </SpotlightCard>

        <SpotlightCard accentColor={wantsHigher ? "#34d399" : "#fbbf24"} className="p-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-zinc-200">
              معدل G3 لدراسة ({studyRow.studytime}) • {wantsHigher ? "يريد الجامعة" : "لا يريد الجامعة"}
            </span>
            <AlertTriangle className="h-4 w-4 text-zinc-300" />
          </div>
          <div dir="ltr" className="mt-2 text-right font-mono text-3xl font-bold text-white">
            {avgGrade} <span className="text-sm text-zinc-300">/ 20</span>
          </div>
          <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-zinc-800">
            <div
              className="h-full rounded-full transition-all duration-300"
              style={{
                width: `${(avgGrade / 20) * 100}%`,
                backgroundColor: wantsHigher ? "#34d399" : "#fbbf24",
              }}
            />
          </div>
        </SpotlightCard>
      </div>

      {/* 2 Highlighted Charts */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <div className="rounded-2xl border border-white/15 bg-[#161922]/85 p-5 backdrop-blur-xl">
          <h3 className="mb-1 text-base font-bold text-white">
            تأثير الرسوب السابق على احتمال الفشل
          </h3>
          <p className="mb-4 text-xs text-zinc-300">
            كلما زاد عدد مرات الرسوب السابق قفزت نسبة الفشل — العمود المضيء يعكس اختيارك ({failRow.failures}).
          </p>
          <div dir="ltr" className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={overview.charts.failure_by_prior}>
                <CartesianGrid strokeDasharray="3 3" stroke={CHART_GRID_STROKE} vertical={false} />
                <XAxis dataKey="failures" tick={CHART_AXIS_TICK} axisLine={CHART_AXIS_LINE} tickLine={false} />
                <YAxis unit="%" domain={[0, 100]} tick={CHART_AXIS_TICK} axisLine={false} tickLine={false} />
                <Tooltip
                  cursor={{ fill: "rgba(255,255,255,0.05)" }}
                  content={<DarkChartTooltip labelPrefix="Past Failures: " valueSuffix="%" />}
                />
                <Bar isAnimationActive={false} dataKey="fail_rate_pct" name="Fail Rate %" radius={[5, 5, 0, 0]}>
                  {overview.charts.failure_by_prior.map((_, idx) => (
                    <Cell
                      key={idx}
                      fill={idx === selectedFailuresIdx ? "#fb7185" : "rgba(244,63,94,0.32)"}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-white/15 bg-[#161922]/85 p-5 backdrop-blur-xl">
          <h3 className="mb-1 text-base font-bold text-white">
            معدل G3 حسب ساعات الدراسة والرغبة بالجامعة
          </h3>
          <p className="mb-4 text-xs text-zinc-300">
            الطلاب الذين يطمحون لإكمال الجامعة يحققون علامات أعلى في جميع مستويات الدراسة.
          </p>
          <div dir="ltr" className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={overview.charts.study_vs_g3}>
                <CartesianGrid strokeDasharray="3 3" stroke={CHART_GRID_STROKE} vertical={false} />
                <XAxis dataKey="studytime" tick={CHART_AXIS_TICK} axisLine={CHART_AXIS_LINE} tickLine={false} />
                <YAxis domain={[0, 16]} tick={CHART_AXIS_TICK} axisLine={false} tickLine={false} />
                <Tooltip
                  cursor={{ fill: "rgba(255,255,255,0.05)" }}
                  content={<DarkChartTooltip labelPrefix="Study Time: " />}
                />
                <Legend wrapperStyle={{ fontSize: "12px", color: "#e4e4e7" }} />
                <Bar isAnimationActive={false} dataKey="wants_higher_yes" name="Higher Ed (Yes)" radius={[4, 4, 0, 0]}>
                  {overview.charts.study_vs_g3.map((_, idx) => (
                    <Cell
                      key={idx}
                      fill={idx === selectedStudyIdx && wantsHigher ? "#34d399" : "rgba(16,185,129,0.3)"}
                    />
                  ))}
                </Bar>
                <Bar isAnimationActive={false} dataKey="wants_higher_no" name="Higher Ed (No)" radius={[4, 4, 0, 0]}>
                  {overview.charts.study_vs_g3.map((_, idx) => (
                    <Cell
                      key={idx}
                      fill={idx === selectedStudyIdx && !wantsHigher ? "#fbbf24" : "rgba(245,158,11,0.3)"}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Restored Compact Formula Card */}
      <FormulaCard
        title="القانون العام لنسبة الرسوب ومعدل العلامة"
        accentHex={ACCENT}
        generalFormula="Fail Rate(c) = (N_fail(c) / N(c)) × 100   |   Mean G3 = (Σ G3_i) / n"
        arabicFormula="نسبة الرسوب بالفئة = (عدد الراسبين في الفئة ÷ عدد طلاب الفئة) × 100   |   معدل العلامة = مجموع العلامات ÷ عدد الطلاب"
        symbols={[
          { symbol: "c", meaning: "فئة عدد مرات الرسوب السابق (0، 1، 2، 3)" },
          { symbol: "N_fail(c)", meaning: "عدد الطلاب الراسبين (G3 < 10) في الفئة c" },
          { symbol: "N(c)", meaning: "إجمالي طلاب الفئة c" },
          { symbol: "Σ G3_i", meaning: "مجموع العلامات النهائية لكل الطلاب" },
          { symbol: "n", meaning: "عدد الطلاب الذين حُسب لهم المعدل" },
        ]}
        example={`الفئة الحالية (${failRow.failures}): نسبة الرسوب = ${failRow.fail_rate_pct}% من أصل ${failRow.students} طالب، ومعدل الدراسة المختارة = ${avgGrade} / 20.`}
      />
    </FadeContent>
  );
}
