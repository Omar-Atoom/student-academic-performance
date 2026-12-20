"use client";

import React from "react";
import { motion } from "framer-motion";
import type { LucideIcon } from "lucide-react";

export interface TabOption<T extends string> {
  id: T;
  label: string;
  icon?: LucideIcon;
  accentHex?: string;
}

interface AnimatedTabsProps<T extends string> {
  tabs: TabOption<T>[];
  activeTab: T;
  onChange: (id: T) => void;
  layoutId?: string;
  size?: "md" | "sm";
  className?: string;
}

export function AnimatedTabs<T extends string>({
  tabs,
  activeTab,
  onChange,
  layoutId = "activeTab",
  size = "md",
  className = "",
}: AnimatedTabsProps<T>) {
  return (
    <div
      role="tablist"
      className={`no-scrollbar flex items-center gap-1 overflow-x-auto rounded-xl border border-white/10 bg-zinc-900/70 p-1 backdrop-blur-md ${className}`}
    >
      {tabs.map((item) => {
        const Icon = item.icon;
        const active = activeTab === item.id;
        const hex = item.accentHex || "#10b981";
        return (
          <button
            key={item.id}
            type="button"
            role="tab"
            aria-selected={active}
            onClick={() => onChange(item.id)}
            className={`relative inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-lg transition-colors duration-150 ${
              size === "md" ? "px-3 py-1.5 text-xs sm:text-[13px]" : "px-2.5 py-1 text-xs"
            } ${
              active
                ? "font-bold text-white"
                : "font-medium text-zinc-400 hover:text-zinc-200"
            }`}
          >
            {active && (
              <motion.span
                layoutId={layoutId}
                transition={{ type: "spring", stiffness: 450, damping: 34 }}
                className="absolute inset-0 rounded-lg border bg-white/[0.06]"
                style={{
                  borderColor: `${hex}66`,
                  boxShadow: `0 0 18px -6px ${hex}99`,
                }}
              />
            )}
            <span className="relative z-10 inline-flex items-center gap-1.5">
              {Icon && (
                <Icon
                  className="h-4 w-4 shrink-0"
                  style={{ color: active ? hex : "#71717a" }}
                />
              )}
              {item.label}
            </span>
          </button>
        );
      })}
    </div>
  );
}
