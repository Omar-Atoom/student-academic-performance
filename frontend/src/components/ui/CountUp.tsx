"use client";

import React, { useEffect, useRef, useState } from "react";

interface CountUpProps {
  to: number;
  from?: number;
  duration?: number;
  decimals?: number;
  separator?: boolean;
  prefix?: string;
  suffix?: string;
  className?: string;
  instant?: boolean;
}

/**
 * Smooth numeric counter with tabular-nums formatting.
 * Automatically snaps immediately when ?instant=1 is present in the URL.
 */
export function CountUp({
  to,
  from = 0,
  duration = 350,
  decimals = 0,
  separator = true,
  prefix = "",
  suffix = "",
  className = "",
  instant = false,
}: CountUpProps) {
  const isInstant = () =>
    instant ||
    (typeof window !== "undefined" &&
      window.location.search.includes("instant=1"));

  const [value, setValue] = useState<number>(() => (isInstant() ? to : from));
  const prevToRef = useRef<number>(isInstant() ? to : from);

  useEffect(() => {
    if (isInstant()) {
      prevToRef.current = to;
      setValue(to);
      return;
    }

    const startVal = prevToRef.current;
    prevToRef.current = to;

    if (startVal === to) {
      setValue(to);
      return;
    }

    let rafId = 0;
    const startTime = performance.now();

    function step(now: number) {
      const elapsed = now - startTime;
      const t = Math.min(elapsed / duration, 1);
      const eased = t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
      setValue(startVal + (to - startVal) * eased);

      if (t < 1) {
        rafId = requestAnimationFrame(step);
      } else {
        setValue(to);
      }
    }

    rafId = requestAnimationFrame(step);
    return () => cancelAnimationFrame(rafId);
  }, [to, duration, instant]);

  const formatted = (() => {
    const fixed = value.toFixed(decimals);
    if (!separator) return fixed;
    const [intPart, decPart] = fixed.split(".");
    const withCommas = Number(intPart).toLocaleString("en-US");
    return decPart !== undefined ? `${withCommas}.${decPart}` : withCommas;
  })();

  return (
    <span className={`tabular-nums ${className}`}>
      {prefix}
      {formatted}
      {suffix}
    </span>
  );
}
