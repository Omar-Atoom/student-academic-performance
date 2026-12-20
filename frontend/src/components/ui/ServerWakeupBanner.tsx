"use client";

import React, { useEffect, useRef, useState } from "react";
import { Loader2 } from "lucide-react";
import { resolveApiBase } from "@/lib/apiBase";

export function ServerWakeupBanner() {
  const [visible, setVisible] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);
  const settledRef = useRef(false);

  useEffect(() => {
    let showTimer: ReturnType<typeof setTimeout> | null = null;
    let tickTimer: ReturnType<typeof setInterval> | null = null;
    let retryTimer: ReturnType<typeof setTimeout> | null = null;
    const startedAt = Date.now();
    const apiBase = resolveApiBase();

    const cleanup = () => {
      if (showTimer) clearTimeout(showTimer);
      if (tickTimer) clearInterval(tickTimer);
      if (retryTimer) clearTimeout(retryTimer);
    };

    showTimer = setTimeout(() => {
      if (!settledRef.current) {
        setVisible(true);
        tickTimer = setInterval(() => {
          setElapsedSec(Math.floor((Date.now() - startedAt) / 1000));
        }, 500);
      }
    }, 1500);

    const ping = async () => {
      if (settledRef.current) return;
      try {
        const res = await fetch(`${apiBase}/health`, {
          method: "GET",
          cache: "no-store",
        });
        if (res.ok) {
          settledRef.current = true;
          cleanup();
          setVisible(false);
          return;
        }
      } catch {
        // Ignore transient cold-start/network errors and retry automatically
      }
      if (!settledRef.current) {
        retryTimer = setTimeout(ping, 2500);
      }
    };

    ping();

    return () => {
      settledRef.current = true;
      cleanup();
    };
  }, []);

  if (!visible) return null;

  return (
    <div
      role="status"
      aria-live="polite"
      className="fixed bottom-4 left-1/2 z-50 flex -translate-x-1/2 items-center gap-2.5 rounded-full border border-emerald-500/35 bg-[#161922]/95 px-4 py-2 text-xs font-semibold text-zinc-100 shadow-2xl backdrop-blur-xl"
    >
      <Loader2 className="h-3.5 w-3.5 animate-spin text-emerald-400" />
      <span>جاري تجهيز الخادم...</span>
      <span className="rounded-md border border-white/10 bg-white/5 px-1.5 py-0.5 font-mono text-[11px] tabular-nums text-emerald-300">
        {elapsedSec}s
      </span>
    </div>
  );
}
