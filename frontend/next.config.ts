import type { NextConfig } from "next";

const EXTERNAL_API_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "");

const nextConfig: NextConfig = {
  reactStrictMode: true,
  async rewrites() {
    const rules = [
      { source: "/health", destination: "/api/health" },
      { source: "/ping", destination: "/api/ping" },
    ];
    if (EXTERNAL_API_URL) {
      rules.push({
        source: "/api/:path*",
        destination: `${EXTERNAL_API_URL}/api/:path*`,
      });
    }
    return rules;
  },
  async headers() {
    const noStore = [
      { key: "Cache-Control", value: "no-store, max-age=0" },
    ];
    return [
      { source: "/health", headers: noStore },
      { source: "/ping", headers: noStore },
      { source: "/api/:path*", headers: noStore },
    ];
  },
};

export default nextConfig;
