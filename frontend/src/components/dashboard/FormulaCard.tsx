"use client";

import React from "react";
import { Calculator } from "lucide-react";

export interface FormulaSymbol {
  symbol: string;
  meaning: string;
}

interface FormulaCardProps {
  title: string;
  accentHex?: string;
  generalFormula: string;
  arabicFormula: string;
  symbols: FormulaSymbol[];
  example: string;
}

/**
 * Compact, high-contrast dark glass FormulaCard with General Formula,
 * Arabic translation, symbol definitions, and real worked example.
 */
export function FormulaCard({
  title,
  accentHex = "#38bdf8",
  generalFormula,
  arabicFormula,
  symbols,
  example,
}: FormulaCardProps) {
  return (
    <div className="relative overflow-hidden rounded-2xl border border-white/15 bg-[#161922]/90 p-4 backdrop-blur-xl sm:p-5">
      <span
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-4 top-0 h-[1.5px] opacity-85"
        style={{
          background: `linear-gradient(90deg, transparent, ${accentHex}, transparent)`,
        }}
      />

      <div className="space-y-3">
        <div className="flex items-center gap-2">
          <span
            className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border"
            style={{
              borderColor: `${accentHex}55`,
              backgroundColor: `${accentHex}20`,
            }}
          >
            <Calculator className="h-3.5 w-3.5" style={{ color: accentHex }} />
          </span>
          <h3 className="text-sm font-bold text-white sm:text-base">{title}</h3>
        </div>

        <div className="grid grid-cols-1 gap-2.5 lg:grid-cols-2">
          <div className="rounded-xl border border-white/15 bg-[#0F1117] p-3">
            <div className="mb-1 text-[11px] font-bold" style={{ color: accentHex }}>
              الصيغة العامة (General Formula)
            </div>
            <div
              dir="ltr"
              className="break-words text-left font-mono text-xs font-bold leading-relaxed text-white sm:text-sm"
            >
              {generalFormula}
            </div>
          </div>

          <div className="rounded-xl border border-white/15 bg-[#0F1117] p-3">
            <div className="mb-1 text-[11px] font-bold" style={{ color: accentHex }}>
              تعريب القانون
            </div>
            <div className="text-xs font-bold leading-relaxed text-zinc-100 sm:text-sm">
              {arabicFormula}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {symbols.map((s, idx) => (
            <div
              key={idx}
              className="flex items-start gap-2 rounded-lg border border-white/10 bg-[#0F1117]/80 px-2.5 py-2 text-xs leading-relaxed"
            >
              <span
                dir="ltr"
                className="shrink-0 rounded border px-1.5 py-0.5 font-mono text-[11px] font-bold"
                style={{
                  borderColor: `${accentHex}55`,
                  backgroundColor: `${accentHex}1f`,
                  color: "#f4f4f5",
                }}
              >
                {s.symbol}
              </span>
              <span className="text-zinc-200">{s.meaning}</span>
            </div>
          ))}
        </div>

        <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3.5 py-2.5 text-xs leading-relaxed text-emerald-100">
          <span className="font-bold text-emerald-300">مثال من بياناتنا: </span>
          {example}
        </div>
      </div>
    </div>
  );
}
