import type { Metadata, Viewport } from "next";
import { JetBrains_Mono } from "next/font/google";
import { ServerWakeupBanner } from "@/components/ui/ServerWakeupBanner";
import "./globals.css";

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#0F1117",
};

export const metadata: Metadata = {
  title: "Student Academic Performance Prediction | Data Mining",
  description:
    "Interactive Educational Data Mining Platform & Early-Warning Predictor",
  manifest: "/manifest.json",
  appleWebApp: {
    capable: true,
    statusBarStyle: "black-translucent",
    title: "Student Perf",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ar" dir="rtl" className={`dark ${jetbrainsMono.variable}`}>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="relative min-h-screen bg-[#0F1117] font-sans text-zinc-100 antialiased selection:bg-emerald-500/30 selection:text-emerald-200">
        {/* Soft, low-distraction atmospheric backdrop */}
        <div
          aria-hidden="true"
          className="pointer-events-none fixed inset-0 z-0 overflow-hidden"
        >
          <div className="absolute inset-0 bg-[radial-gradient(#ffffff0d_1px,transparent_1px)] [background-size:24px_24px] opacity-15" />
          <div className="aurora-glow absolute -top-56 left-1/2 h-[380px] w-[800px] -translate-x-1/2 rounded-full bg-gradient-to-r from-zinc-400/12 via-emerald-500/12 to-sky-500/12 opacity-20 blur-[130px]" />
        </div>
        <div className="relative z-10">{children}</div>
        <ServerWakeupBanner />
      </body>
    </html>
  );
}
