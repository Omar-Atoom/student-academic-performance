"use client";

import React from "react";
import type { LucideIcon } from "lucide-react";

export interface DockItem<T extends string> {
  id: T;
  label: string;
  icon: LucideIcon;
  accentHex: string;
}

interface FloatingDockProps<T extends string> {
  items: DockItem<T>[];
  activeId: T;
  onSelect: (id: T) => void;
}

/**
 * Floating vertical icon dock on the right side (desktop RTL) and compact bottom bar on mobile.
 */
export function FloatingDock<T extends string>({
  items,
  activeId,
  onSelect,
}: FloatingDockProps<T>) {
  return (
    <>
      {/* Desktop right floating vertical dock */}
      <aside
        aria-label="تنقل سريع بين الأقسام"
        className="fixed right-3 top-1/2 z-40 hidden -translate-y-1/2 flex-col gap-2 rounded-2xl border border-white/10 bg-zinc-950/85 p-2 shadow-[0_12px_40px_rgba(0,0,0,0.65)] backdrop-blur-xl lg:flex"
      >
        {items.map((item) => {
          const Icon = item.icon;
          const active = item.id === activeId;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelect(item.id)}
              aria-label={item.label}
              className="group relative flex h-10 w-10 items-center justify-center rounded-xl border transition-all duration-200 hover:-translate-x-1 hover:scale-110"
              style={{
                borderColor: active ? `${item.accentHex}88` : "rgba(255,255,255,0.08)",
                backgroundColor: active ? `${item.accentHex}24` : "rgba(24,24,27,0.7)",
                boxShadow: active ? `0 0 18px -4px ${item.accentHex}` : undefined,
              }}
            >
              <Icon
                className="h-4 w-4 transition-transform"
                style={{ color: item.accentHex }}
                strokeWidth={1.9}
              />
              {/* Floating Tooltip appearing to the left */}
              <span className="pointer-events-none absolute right-12 whitespace-nowrap rounded-lg border border-white/15 bg-zinc-950/95 px-2.5 py-1 text-xs font-semibold text-white opacity-0 shadow-xl backdrop-blur-md transition-opacity duration-150 group-hover:opacity-100">
                {item.label}
              </span>
            </button>
          );
        })}
      </aside>

      {/* Mobile compact bottom dock */}
      <nav
        aria-label="تنقل الموبايل"
        className="fixed inset-x-2.5 bottom-2.5 z-40 flex items-center justify-around rounded-2xl border border-white/15 bg-zinc-950/92 px-1.5 py-2 shadow-[0_8px_32px_rgba(0,0,0,0.75)] backdrop-blur-xl lg:hidden"
      >
        {items.map((item) => {
          const Icon = item.icon;
          const active = item.id === activeId;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelect(item.id)}
              aria-label={item.label}
              className="flex h-9 w-9 items-center justify-center rounded-xl border transition-colors"
              style={{
                borderColor: active ? `${item.accentHex}88` : "transparent",
                backgroundColor: active ? `${item.accentHex}24` : "transparent",
              }}
            >
              <Icon
                className="h-4 w-4"
                style={{ color: active ? item.accentHex : "#a1a1aa" }}
                strokeWidth={1.9}
              />
            </button>
          );
        })}
      </nav>
    </>
  );
}
