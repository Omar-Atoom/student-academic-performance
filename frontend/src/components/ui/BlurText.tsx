"use client";

import React from "react";
import { motion } from "framer-motion";

interface BlurTextProps {
  children: React.ReactNode;
  className?: string;
}

/**
 * Smooth blur-to-sharp entrance headline (instant when ?instant=1).
 */
export function BlurText({ children, className = "" }: BlurTextProps) {
  const isInstant =
    typeof window !== "undefined" &&
    window.location.search.includes("instant=1");

  if (isInstant) {
    return <span className={className}>{children}</span>;
  }

  return (
    <motion.span
      initial={{ opacity: 0, filter: "blur(8px)", y: 6 }}
      animate={{ opacity: 1, filter: "blur(0px)", y: 0 }}
      transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
      className={`inline-block ${className}`}
    >
      {children}
    </motion.span>
  );
}
