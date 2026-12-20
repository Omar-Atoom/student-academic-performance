"use client";

import React from "react";
import { motion } from "framer-motion";

interface FadeContentProps {
  children: React.ReactNode;
  delay?: number;
  duration?: number;
  yOffset?: number;
  className?: string;
}

/**
 * Subtle fade-in container. Skips motion when ?instant=1 is in the URL for crisp captures.
 */
export function FadeContent({
  children,
  delay = 0,
  duration = 0.22,
  yOffset = 6,
  className = "",
}: FadeContentProps) {
  const isInstant =
    typeof window !== "undefined" &&
    window.location.search.includes("instant=1");

  if (isInstant) {
    return <div className={className}>{children}</div>;
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: yOffset }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration, delay, ease: [0.22, 1, 0.36, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
}
