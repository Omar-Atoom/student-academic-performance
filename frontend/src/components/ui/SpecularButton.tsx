"use client";

import React, { useRef, useState } from "react";

export type ButtonVariant =
  | "emerald"
  | "silver"
  | "sky"
  | "rose"
  | "amber"
  | "violet"
  | "blue"
  | "glass";

interface SpecularButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  children: React.ReactNode;
  variant?: ButtonVariant;
}

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  emerald:
    "border-emerald-400/40 bg-emerald-500/20 text-emerald-100 shadow-[0_0_24px_-8px_rgba(16,185,129,0.55)] hover:border-emerald-400/70 hover:bg-emerald-500/30",
  silver:
    "border-white/25 bg-white/10 text-white shadow-[0_0_24px_-8px_rgba(255,255,255,0.3)] hover:border-white/45 hover:bg-white/20",
  sky: "border-sky-400/40 bg-sky-500/20 text-sky-100 shadow-[0_0_24px_-8px_rgba(14,165,233,0.55)] hover:border-sky-400/70 hover:bg-sky-500/30",
  rose: "border-rose-400/40 bg-rose-500/20 text-rose-100 shadow-[0_0_24px_-8px_rgba(244,63,94,0.55)] hover:border-rose-400/70 hover:bg-rose-500/30",
  amber:
    "border-amber-400/40 bg-amber-500/20 text-amber-100 shadow-[0_0_24px_-8px_rgba(245,158,11,0.55)] hover:border-amber-400/70 hover:bg-amber-500/30",
  violet:
    "border-violet-400/40 bg-violet-500/20 text-violet-100 shadow-[0_0_24px_-8px_rgba(139,92,246,0.55)] hover:border-violet-400/70 hover:bg-violet-500/30",
  blue: "border-blue-400/40 bg-blue-500/20 text-blue-100 shadow-[0_0_24px_-8px_rgba(59,130,246,0.55)] hover:border-blue-400/70 hover:bg-blue-500/30",
  glass:
    "border-white/15 bg-zinc-900/75 text-zinc-100 hover:border-white/30 hover:bg-zinc-800/85",
};

export function SpecularButton({
  children,
  className = "",
  variant = "emerald",
  onMouseMove,
  onMouseLeave,
  disabled,
  ...props
}: SpecularButtonProps) {
  const btnRef = useRef<HTMLButtonElement>(null);
  const [pos, setPos] = useState({ x: 0, y: 0 });
  const [hovered, setHovered] = useState(false);

  function handleMouseMove(e: React.MouseEvent<HTMLButtonElement>) {
    if (btnRef.current) {
      const rect = btnRef.current.getBoundingClientRect();
      setPos({ x: e.clientX - rect.left, y: e.clientY - rect.top });
      setHovered(true);
    }
    onMouseMove?.(e);
  }

  return (
    <button
      ref={btnRef}
      disabled={disabled}
      onMouseMove={handleMouseMove}
      onMouseLeave={(e) => {
        setHovered(false);
        onMouseLeave?.(e);
      }}
      className={`group relative inline-flex items-center justify-center gap-2 overflow-hidden rounded-xl border px-4 py-2.5 text-sm font-semibold backdrop-blur-md transition-all duration-200 active:scale-[0.99] disabled:cursor-not-allowed disabled:opacity-50 ${VARIANT_CLASSES[variant]} ${className}`}
      {...props}
    >
      <span
        aria-hidden="true"
        className="pointer-events-none absolute -inset-px transition-opacity duration-200"
        style={{
          opacity: hovered && !disabled ? 1 : 0,
          background: `radial-gradient(120px circle at ${pos.x}px ${pos.y}px, rgba(255,255,255,0.22), transparent 70%)`,
        }}
      />
      <span
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-3 top-0 h-px bg-gradient-to-r from-transparent via-white/40 to-transparent"
      />
      <span className="relative z-10 inline-flex items-center gap-2">
        {children}
      </span>
    </button>
  );
}
