"use client";

import React from "react";

interface ShinyTextProps {
  children: React.ReactNode;
  variant?: "hero" | "badge";
  className?: string;
}

export function ShinyText({
  children,
  variant = "hero",
  className = "",
}: ShinyTextProps) {
  return (
    <span
      className={`${
        variant === "hero" ? "shiny-text-metallic" : "shiny-badge-text"
      } ${className}`}
    >
      {children}
    </span>
  );
}
