"use client";

import React from "react";
import { CountUp } from "./CountUp";

export type RiskAccent = "emerald" | "amber" | "rose";

interface AnimatedCircularProgressBarProps {
  value: number;
  max?: number;
  min?: number;
  size?: number;
  strokeWidth?: number;
  accent?: RiskAccent;
  decimals?: number;
  suffix?: string;
  unitLabel?: string;
}

const ACCENT_MAP: Record<
  RiskAccent,
  { stroke: string; glow: string; text: string; track: string }
> = {
  emerald: {
    stroke: "#10b981",
    glow: "rgba(16, 185, 129, 0.38)",
    text: "text-emerald-300",
    track: "rgba(255, 255, 255, 0.08)",
  },
  amber: {
    stroke: "#f59e0b",
    glow: "rgba(245, 158, 11, 0.38)",
    text: "text-amber-300",
    track: "rgba(255, 255, 255, 0.08)",
  },
  rose: {
    stroke: "#f43f5e",
    glow: "rgba(244, 63, 94, 0.42)",
    text: "text-rose-300",
    track: "rgba(255, 255, 255, 0.08)",
  },
};

export function AnimatedCircularProgressBar({
  value,
  max = 100,
  min = 0,
  size = 104,
  strokeWidth = 8,
  accent = "emerald",
  decimals = 1,
  suffix = "",
  unitLabel,
}: AnimatedCircularProgressBarProps) {
  const clamped = Math.max(min, Math.min(max, value));
  const pct = max === min ? 0 : ((clamped - min) / (max - min)) * 100;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference - (pct / 100) * circumference;
  const palette = ACCENT_MAP[accent];

  const isInstant =
    typeof window !== "undefined" &&
    window.location.search.includes("instant=1");

  return (
    <div
      className="relative inline-flex shrink-0 items-center justify-center"
      style={{ width: size, height: size }}
    >
      <svg
        width={size}
        height={size}
        viewBox={`0 0 ${size} ${size}`}
        className="-rotate-90"
        style={{ filter: `drop-shadow(0 0 10px ${palette.glow})` }}
      >
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="transparent"
          stroke={palette.track}
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="transparent"
          stroke={palette.stroke}
          strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={dashOffset}
          strokeLinecap="round"
          className={
            isInstant ? "" : "transition-[stroke-dashoffset,stroke] duration-500 ease-out"
          }
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span className="font-mono text-lg font-bold tracking-tight text-white">
          <CountUp to={clamped} decimals={decimals} suffix={suffix} duration={400} />
        </span>
        {unitLabel && (
          <span className={`mt-0.5 text-[10px] font-semibold ${palette.text}`}>
            {unitLabel}
          </span>
        )}
      </div>
    </div>
  );
}
