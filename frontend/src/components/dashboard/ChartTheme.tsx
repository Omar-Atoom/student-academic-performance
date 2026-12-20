"use client";

import React from "react";

export const CHART_GRID_STROKE = "rgba(255,255,255,0.06)";
export const CHART_AXIS_TICK = { fill: "#a1a1aa", fontSize: 11 };
export const CHART_AXIS_LINE = { stroke: "rgba(255,255,255,0.1)" };

interface TooltipPayloadItem {
  name?: string;
  value?: number | string;
  color?: string;
  dataKey?: string;
}

interface DarkChartTooltipProps {
  active?: boolean;
  payload?: TooltipPayloadItem[];
  label?: string | number;
  labelPrefix?: string;
  valueSuffix?: string;
}

export function DarkChartTooltip({
  active,
  payload,
  label,
  labelPrefix = "",
  valueSuffix = "",
}: DarkChartTooltipProps) {
  if (!active || !payload || payload.length === 0) return null;

  return (
    <div className="rounded-xl border border-white/15 bg-[#09090b]/95 px-3 py-2 text-right text-xs text-zinc-100 shadow-[0_12px_32px_rgba(0,0,0,0.75)] backdrop-blur-xl">
      {label !== undefined && label !== "" && (
        <div className="mb-1.5 border-b border-white/10 pb-1 font-bold text-white">
          {labelPrefix}
          {label}
        </div>
      )}
      <div className="space-y-1">
        {payload.map((entry, idx) => (
          <div key={idx} className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-1.5 text-zinc-300">
              <span
                className="h-2 w-2 rounded-full"
                style={{ backgroundColor: entry.color || "#10b981" }}
              />
              {entry.name}
            </span>
            <span
              dir="ltr"
              className="font-mono font-bold tabular-nums text-white"
            >
              {entry.value}
              {valueSuffix}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function getRiskTierPillClass(tier: string): string {
  const normalized = tier.toLowerCase();
  if (
    normalized.includes("high") ||
    normalized.includes("fail") ||
    normalized.includes("مساعدة")
  ) {
    return "border-rose-500/35 bg-rose-500/15 text-rose-300";
  }
  if (
    normalized.includes("medium") ||
    normalized.includes("moderate") ||
    normalized.includes("متابعة")
  ) {
    return "border-amber-500/35 bg-amber-500/15 text-amber-300";
  }
  return "border-emerald-500/35 bg-emerald-500/15 text-emerald-300";
}

export function getSimpleRiskLabel(tier: string): string {
  if (tier === "High Risk") return "يحتاج مساعدة";
  if (tier === "Medium Risk") return "يحتاج متابعة";
  if (tier === "Low Risk") return "وضع ممتاز";
  return tier;
}

export function translateRecommendation(rec: string): string {
  const lower = rec.toLowerCase();
  if (lower.includes("prior class failure") || lower.includes("prior failure")) {
    return "يوجد رسوب سابق: يُنصح بجلسات تقوية ومتابعة المفاهيم الأساسية.";
  }
  if (lower.includes("absence")) {
    return "الغياب مرتفع (10 أيام أو أكثر): يُنصح بتنبيه حضور وجلسة مع المرشد.";
  }
  if (lower.includes("study time") || lower.includes("low weekly study")) {
    return "ساعات الدراسة قليلة: يُنصح بإعداد جدول من 4 إلى 6 ساعات أسبوعياً.";
  }
  if (lower.includes("higher-education") || lower.includes("higher education")) {
    return "الدافعية نحو الجامعة منخفضة: يُنصح بجلسة توجيه أكاديمي.";
  }
  if (lower.includes("extra school") || lower.includes("educational support")) {
    return "يُنصح بتسجيل الطالب في الدعم المدرسي الإضافي فوراً.";
  }
  if (lower.includes("enrichment") || lower.includes("strong performance")) {
    return "أداء ممتاز متوقع: شجّع الطالب على الأنشطة الإثرائية المتقدمة.";
  }
  if (lower.includes("monitor") || lower.includes("check-in")) {
    return "حالة متوسطة: يُنصح بمتابعة دورية قبل الامتحان القادم.";
  }
  return rec;
}

export function downloadCsvFile(filename: string, headers: string[], rows: Array<Array<string | number | null | undefined>>) {
  const csv = [
    headers.join(","),
    ...rows.map((r) =>
      r.map((val) => {
        const s = String(val ?? "");
        return s.includes(",") || s.includes('"') ? `"${s.replaceAll('"', '""')}"` : s;
      }).join(",")
    ),
  ].join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
