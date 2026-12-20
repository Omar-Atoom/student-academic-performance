"use client";

import React, { useRef, useState } from "react";

interface SpotlightCardProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
  spotlightColor?: string;
  borderSpotlightColor?: string;
  accentColor?: string;
  glare?: boolean;
}

/**
 * High-contrast dark slate glass card with pointer-tracking radial spotlight and 1.5px top accent hairline.
 */
export function SpotlightCard({
  children,
  className = "",
  spotlightColor = "rgba(255, 255, 255, 0.07)",
  borderSpotlightColor = "rgba(255, 255, 255, 0.28)",
  accentColor,
  glare = false,
  onMouseMove,
  onMouseLeave,
  ...props
}: SpotlightCardProps) {
  const cardRef = useRef<HTMLDivElement>(null);
  const [coords, setCoords] = useState({ x: 0, y: 0 });
  const [opacity, setOpacity] = useState(0);

  function handleMouseMove(e: React.MouseEvent<HTMLDivElement>) {
    if (cardRef.current) {
      const rect = cardRef.current.getBoundingClientRect();
      setCoords({
        x: e.clientX - rect.left,
        y: e.clientY - rect.top,
      });
      setOpacity(1);
    }
    onMouseMove?.(e);
  }

  function handleMouseLeave(e: React.MouseEvent<HTMLDivElement>) {
    setOpacity(0);
    onMouseLeave?.(e);
  }

  return (
    <div
      ref={cardRef}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      className={`group relative overflow-hidden rounded-2xl border border-white/15 bg-[#161922]/85 backdrop-blur-xl transition-colors duration-300 hover:border-white/25 ${
        glare ? "glare-hover-card" : ""
      } ${className}`}
      {...props}
    >
      {accentColor && (
        <span
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-4 top-0 z-20 h-[1.5px] opacity-85"
          style={{
            background: `linear-gradient(90deg, transparent, ${accentColor}, transparent)`,
          }}
        />
      )}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -inset-px transition-opacity duration-300"
        style={{
          opacity,
          background: `radial-gradient(360px circle at ${coords.x}px ${coords.y}px, ${spotlightColor}, transparent 75%)`,
        }}
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 rounded-2xl p-px transition-opacity duration-300"
        style={{
          opacity,
          background: `radial-gradient(240px circle at ${coords.x}px ${coords.y}px, ${borderSpotlightColor}, transparent 70%)`,
          WebkitMask:
            "linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0)",
          WebkitMaskComposite: "xor",
          maskComposite: "exclude",
        }}
      />
      <div className="relative z-10 h-full">{children}</div>
    </div>
  );
}
