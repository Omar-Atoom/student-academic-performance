"use client";

import React, { useEffect, useId, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Check, ChevronDown } from "lucide-react";

/* -------------------------------------------------------------------------- */
/*                                 GlassSlider                                */
/* -------------------------------------------------------------------------- */

interface GlassSliderProps {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  unit?: string;
  accentHex?: string;
  onChange: (value: number) => void;
}

export function GlassSlider({
  label,
  value,
  min,
  max,
  step = 1,
  unit = "",
  accentHex = "#10b981",
  onChange,
}: GlassSliderProps) {
  const id = useId();
  const pct = max === min ? 0 : ((value - min) / (max - min)) * 100;

  return (
    <div className="flex flex-col justify-between rounded-xl border border-white/10 bg-[#09090b]/85 p-3 transition-colors hover:border-white/20">
      <div className="mb-3 flex items-center justify-between gap-2">
        <label htmlFor={id} className="text-xs font-semibold text-zinc-200">
          {label}
        </label>
        <span
          className="shrink-0 rounded-md border px-2 py-0.5 font-mono text-xs font-bold tabular-nums"
          style={{
            borderColor: `${accentHex}55`,
            backgroundColor: `${accentHex}22`,
            color: accentHex,
          }}
        >
          {value}
          {unit}
        </span>
      </div>

      <div dir="ltr" className="relative flex h-5 items-center">
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-zinc-800">
          <div
            className="h-full rounded-full transition-all duration-75"
            style={{ width: `${pct}%`, backgroundColor: accentHex }}
          />
        </div>
        <div
          aria-hidden="true"
          className="pointer-events-none absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full border bg-zinc-950"
          style={{
            left: `${pct}%`,
            borderColor: accentHex,
            boxShadow: `0 0 10px ${accentHex}aa`,
          }}
        >
          <div
            className="absolute inset-1 rounded-full"
            style={{ backgroundColor: accentHex }}
          />
        </div>
        <input
          id={id}
          type="range"
          min={min}
          max={max}
          step={step}
          value={value}
          onChange={(e) => onChange(Number(e.target.value))}
          className="absolute inset-0 h-full w-full cursor-pointer opacity-0"
        />
      </div>

      <div
        dir="ltr"
        className="mt-1 flex justify-between font-mono text-[10px] tabular-nums text-zinc-300"
      >
        <span>{min}</span>
        <span>{max}</span>
      </div>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*                                GlassCheckbox                               */
/* -------------------------------------------------------------------------- */

interface GlassCheckboxProps {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  accentHex?: string;
}

export function GlassCheckbox({
  label,
  checked,
  onChange,
  accentHex = "#10b981",
}: GlassCheckboxProps) {
  return (
    <button
      type="button"
      role="checkbox"
      aria-checked={checked}
      onClick={() => onChange(!checked)}
      className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-[#09090b]/85 px-3 py-2 text-xs font-semibold text-zinc-200 transition-colors hover:border-white/25"
    >
      <span
        className="flex h-4 w-4 shrink-0 items-center justify-center rounded border transition-colors"
        style={{
          borderColor: checked ? accentHex : "rgba(255,255,255,0.25)",
          backgroundColor: checked ? `${accentHex}33` : "transparent",
        }}
      >
        {checked && <Check className="h-3 w-3" style={{ color: accentHex }} />}
      </span>
      <span>{label}</span>
    </button>
  );
}

/* -------------------------------------------------------------------------- */
/*                                 GlassSelect                                */
/* -------------------------------------------------------------------------- */

export interface SelectOption<T extends string> {
  value: T;
  label: string;
}

interface GlassSelectProps<T extends string> {
  label?: string;
  value: T;
  options: SelectOption<T>[];
  onChange: (value: T) => void;
  compact?: boolean;
  className?: string;
}

export function GlassSelect<T extends string>({
  label,
  value,
  options,
  onChange,
  compact = false,
  className = "",
}: GlassSelectProps<T>) {
  const [open, setOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const selected = options.find((o) => o.value === value) ?? options[0];

  useEffect(() => {
    function handleOutside(e: MouseEvent) {
      if (
        containerRef.current &&
        !containerRef.current.contains(e.target as Node)
      ) {
        setOpen(false);
      }
    }
    function handleKey(e: KeyboardEvent) {
      if (e.key === "Escape") setOpen(false);
    }
    document.addEventListener("mousedown", handleOutside);
    document.addEventListener("keydown", handleKey);
    return () => {
      document.removeEventListener("mousedown", handleOutside);
      document.removeEventListener("keydown", handleKey);
    };
  }, []);

  return (
    <div ref={containerRef} className={`relative ${className}`}>
      {label && (
        <span className="mb-1.5 block text-xs font-semibold text-zinc-200">
          {label}
        </span>
      )}
      <button
        type="button"
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen((prev) => !prev)}
        className={`flex w-full items-center justify-between gap-2 rounded-xl border border-white/10 bg-[#09090b]/85 text-right text-zinc-100 backdrop-blur-md transition-colors hover:border-white/25 focus:border-emerald-500/55 focus:outline-none ${
          compact ? "px-3 py-1.5 text-xs font-medium" : "px-3 py-2 text-sm"
        }`}
      >
        <span className="truncate">{selected?.label}</span>
        <ChevronDown
          className={`h-4 w-4 shrink-0 text-zinc-400 transition-transform duration-150 ${
            open ? "rotate-180 text-white" : ""
          }`}
        />
      </button>

      <AnimatePresence>
        {open && (
          <motion.ul
            role="listbox"
            initial={{ opacity: 0, y: -4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -4 }}
            transition={{ duration: 0.12 }}
            className="absolute left-0 right-0 z-50 mt-1.5 max-h-60 overflow-auto rounded-xl border border-white/15 bg-[#09090b]/95 p-1 shadow-[0_16px_40px_rgba(0,0,0,0.75)] backdrop-blur-xl"
          >
            {options.map((opt) => {
              const isSelected = opt.value === value;
              return (
                <li key={opt.value}>
                  <button
                    type="button"
                    role="option"
                    aria-selected={isSelected}
                    onClick={() => {
                      onChange(opt.value);
                      setOpen(false);
                    }}
                    className={`flex w-full items-center justify-between gap-2 rounded-lg px-2.5 py-2 text-right transition-colors ${
                      compact ? "text-xs" : "text-sm"
                    } ${
                      isSelected
                        ? "bg-white/10 font-bold text-white"
                        : "text-zinc-300 hover:bg-white/5 hover:text-white"
                    }`}
                  >
                    <span className="truncate">{opt.label}</span>
                    {isSelected && <Check className="h-3.5 w-3.5 shrink-0 text-emerald-400" />}
                  </button>
                </li>
              );
            })}
          </motion.ul>
        )}
      </AnimatePresence>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*                              GlassNumberInput                              */
/* -------------------------------------------------------------------------- */

interface GlassNumberInputProps {
  label: string;
  value: number;
  min?: number;
  max?: number;
  step?: number;
  onChange: (value: number) => void;
  compact?: boolean;
}

export function GlassNumberInput({
  label,
  value,
  min,
  max,
  step,
  onChange,
  compact = false,
}: GlassNumberInputProps) {
  const id = useId();
  return (
    <label htmlFor={id} className="block">
      <span className="mb-1.5 block text-xs font-semibold text-zinc-200">
        {label}
      </span>
      <input
        id={id}
        dir="ltr"
        type="number"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className={`w-full rounded-xl border border-white/10 bg-[#09090b]/85 text-center font-mono font-bold tabular-nums text-white transition-colors hover:border-white/25 focus:border-emerald-500/55 focus:outline-none ${
          compact ? "px-2.5 py-1.5 text-xs" : "px-3 py-2 text-sm"
        }`}
      />
    </label>
  );
}

/* -------------------------------------------------------------------------- */
/*                               GlassAccordion                               */
/* -------------------------------------------------------------------------- */

interface GlassAccordionProps {
  title: string;
  subtitle?: string;
  open: boolean;
  onToggle: () => void;
  children: React.ReactNode;
}

export function GlassAccordion({
  title,
  subtitle,
  open,
  onToggle,
  children,
}: GlassAccordionProps) {
  return (
    <div className="overflow-hidden rounded-xl border border-white/10 bg-[#09090b]/70">
      <button
        type="button"
        aria-expanded={open}
        onClick={onToggle}
        className="flex w-full items-center justify-between gap-3 px-4 py-3 text-right transition-colors hover:bg-white/[0.03]"
      >
        <div className="min-w-0">
          <div className="text-xs font-bold text-zinc-200">{title}</div>
          {subtitle && (
            <div className="mt-0.5 text-[11px] text-zinc-400">{subtitle}</div>
          )}
        </div>
        <ChevronDown
          className={`h-4 w-4 shrink-0 text-zinc-400 transition-transform duration-150 ${
            open ? "rotate-180 text-white" : ""
          }`}
        />
      </button>

      <AnimatePresence initial={false}>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
            className="overflow-hidden"
          >
            <div className="border-t border-white/10 p-4">{children}</div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*                                SkeletonGrid                                */
/* -------------------------------------------------------------------------- */

export function SkeletonGrid() {
  return (
    <div className="min-h-screen bg-[#09090B] p-6">
      <div className="mx-auto max-w-7xl space-y-6">
        <div className="h-16 animate-pulse rounded-2xl border border-white/5 bg-zinc-900/60" />
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <div
              key={i}
              className="h-28 animate-pulse rounded-2xl border border-white/5 bg-zinc-900/60"
            />
          ))}
        </div>
        <div className="h-72 animate-pulse rounded-2xl border border-white/5 bg-zinc-900/60" />
      </div>
    </div>
  );
}
