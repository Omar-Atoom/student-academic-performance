"use client";

import React from "react";

interface BorderBeamProps {
  duration?: number;
  colorFrom?: string;
  colorVia?: string;
  colorTo?: string;
  className?: string;
}

export function BorderBeam({
  duration = 6.5,
  colorFrom = "rgba(16, 185, 129, 0.18)",
  colorVia = "rgba(16, 185, 129, 0.95)",
  colorTo = "rgba(110, 231, 183, 0.65)",
  className = "",
}: BorderBeamProps) {
  return (
    <div
      aria-hidden="true"
      className={`border-beam-ring pointer-events-none absolute inset-0 z-20 rounded-[inherit] p-[1.5px] ${className}`}
      style={
        {
          "--beam-duration": `${duration}s`,
          "--beam-from": colorFrom,
          "--beam-via": colorVia,
          "--beam-to": colorTo,
        } as React.CSSProperties
      }
    />
  );
}
