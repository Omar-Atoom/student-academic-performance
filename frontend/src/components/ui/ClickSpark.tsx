"use client";

import React, { useState } from "react";

interface Spark {
  id: number;
  x: number;
  y: number;
}

interface ClickSparkProps {
  children: React.ReactNode;
  color?: string;
}

/**
 * Lightweight SSR-safe click spark effect in the active section's accent color.
 */
export function ClickSpark({ children, color = "#10b981" }: ClickSparkProps) {
  const [sparks, setSparks] = useState<Spark[]>([]);

  function handleClick(e: React.MouseEvent<HTMLDivElement>) {
    if (
      typeof window !== "undefined" &&
      window.location.search.includes("instant=1")
    ) {
      return;
    }
    const id = Date.now() + Math.random();
    const next = { id, x: e.clientX, y: e.clientY };
    setSparks((prev) => [...prev.slice(-4), next]);
    window.setTimeout(() => {
      setSparks((prev) => prev.filter((s) => s.id !== id));
    }, 450);
  }

  return (
    <div onClick={handleClick} className="relative min-h-screen">
      {children}
      <div
        aria-hidden="true"
        className="pointer-events-none fixed inset-0 z-50 overflow-hidden"
      >
        {sparks.map((s) => (
          <div
            key={s.id}
            style={{ left: s.x, top: s.y }}
            className="absolute h-0 w-0"
          >
            {[0, 45, 90, 135, 180, 225, 270, 315].map((deg) => (
              <span
                key={deg}
                className="absolute left-0 top-0 h-0.5 w-3 origin-left rounded-full opacity-0 transition-all duration-300"
                style={{
                  backgroundColor: color,
                  transform: `rotate(${deg}deg) translateX(6px)`,
                  animation: "spark-fade 420ms ease-out forwards",
                }}
              />
            ))}
          </div>
        ))}
      </div>
      <style jsx>{`
        @keyframes spark-fade {
          0% {
            opacity: 0.9;
            width: 8px;
          }
          100% {
            opacity: 0;
            width: 0px;
            transform: rotate(0deg) translateX(18px);
          }
        }
      `}</style>
    </div>
  );
}
