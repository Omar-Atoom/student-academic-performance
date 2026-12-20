"use client";
// * ============================================================
// * Tab 0: Overview — الواجهة الرئيسية التعريفية للمشروع
// * Owner    : Omar Ibrahim Atoom (232414)
// * Features : Project idea, quick Pass-Mark slider, 4 KPIs, 6-module Bento grid & Team
// * Data Src : GET /api/overview
// * ============================================================

import React, { useMemo, useState } from "react";
import {
  ArrowLeft,
  Home,
  BookOpen,
  AlertTriangle,
  Target,
  ShieldCheck,
  Layers,
  FileSpreadsheet,
  Users,
  CheckCircle2,
  Activity,
  Award,
  Sparkles,
} from "lucide-react";
import type { OverviewResponse } from "@/lib/api";
import { SpotlightCard } from "@/components/ui/SpotlightCard";
import { CountUp } from "@/components/ui/CountUp";
import { SpecularButton } from "@/components/ui/SpecularButton";
import { BlurText } from "@/components/ui/BlurText";
import { FadeContent } from "@/components/ui/FadeContent";
import { GlassSlider } from "@/components/ui/GlassControls";
import { FormulaCard } from "./FormulaCard";

export type ModuleTabKey =
  | "subjects"
  | "reasons"
  | "early"
  | "absences"
  | "groups"
  | "midterm";

interface OverviewTabProps {
  overview: OverviewResponse;
  onNavigate: (tab: ModuleTabKey) => void;
}

const MODULES: Array<{
  id: ModuleTabKey;
  path: string;
  titleAr: string;
  descAr: string;
  ownerEn: string;
  accentHex: string;
  icon: typeof BookOpen;
}> = [
  {
    id: "subjects",
    path: "/Subjects",
    titleAr: "البيانات والمواد",
    descAr: "اختر المواد (Math / Portuguese) وحدّد علامة نجاح منفصلة لكل مادة وتصفّح الـ 33 خاصية.",
    ownerEn: "Ali Atoom",
    accentHex: "#38bdf8",
    icon: BookOpen,
  },
  {
    id: "reasons",
    path: "/RiskFactors",
    titleAr: "أسباب الرسوب",
    descAr: "محاكي تفاعلي وبطاقات توضيحية لأثر الرسوب السابق وساعات الدراسة والهدف الجامعي.",
    ownerEn: "Obada Al-Raoush",
    accentHex: "#fb7185",
    icon: AlertTriangle,
  },
  {
    id: "early",
    path: "/EarlyCheck",
    titleAr: "الفحص المبكر",
    descAr: "فحص طالب من بداية الفصل بدون G1/G2 مع توصيات عربية فورية وتصدير CSV.",
    ownerEn: "Arafa Halawah",
    accentHex: "#fbbf24",
    icon: Target,
  },
  {
    id: "absences",
    path: "/QualityIQR",
    titleAr: "الغيابات والجودة",
    descAr: "حاسبة IQR تفاعلية لاختبار أيام غياب الطالب وفحص ملفات الغياب.",
    ownerEn: "Zaid Al-Harahsheh",
    accentHex: "#a78bfa",
    icon: ShieldCheck,
  },
  {
    id: "groups",
    path: "/StudentGroups",
    titleAr: "مجموعات الطلبة",
    descAr: "صنّف أي طالب داخل المجموعات الأربع (K-Means) وفلتر أنماط الخطر.",
    ownerEn: "Kareem Zureiqat",
    accentHex: "#60a5fa",
    icon: Layers,
  },
  {
    id: "midterm",
    path: "/MidtermCSV",
    titleAr: "منتصف الفصل و CSV",
    descAr: "توقع العلامة بمنتصف الفصل (G1/G2) + مختبر الخطأ + فحص صف كامل.",
    ownerEn: "Shurahbil Alwan",
    accentHex: "#34d399",
    icon: FileSpreadsheet,
  },
];

const TEAM_EN: Array<{
  name: string;
  id: string;
  role: string;
  accent: string;
  icon: typeof BookOpen;
  tabId?: ModuleTabKey;
}> = [
  { name: "Omar Ibrahim Atoom", id: "232414", role: "Overview", accent: "#e4e4e7", icon: Home },
  { name: "Ali Hasan Atoom", id: "242038", role: "Subjects & Data", accent: "#38bdf8", icon: BookOpen, tabId: "subjects" },
  { name: "Obada Abdullah Al-Raoush", id: "230762", role: "Risk Factors", accent: "#fb7185", icon: AlertTriangle, tabId: "reasons" },
  { name: "Arafa Nimer Halawah", id: "221780", role: "Early Check", accent: "#fbbf24", icon: Target, tabId: "early" },
  { name: "Zaid Abdelkarim Al-Harahsheh", id: "230165", role: "Absences & IQR", accent: "#a78bfa", icon: ShieldCheck, tabId: "absences" },
  { name: "Kareem Fawzi Zureiqat", id: "231583", role: "Student Groups", accent: "#60a5fa", icon: Layers, tabId: "groups" },
  { name: "Shurahbil Jamal Alwan", id: "231770", role: "Mid-Term & CSV", accent: "#34d399", icon: FileSpreadsheet, tabId: "midterm" },
];

export function OverviewTab({ overview, onNavigate }: OverviewTabProps) {
  const [passMark, setPassMark] = useState(10);
  const kpis = overview.kpis;
  const earlyPct = kpis.early_best_auc * 100;

  // Live overview recalculation across all 1,044 students
  const livePass = useMemo(() => {
    let passed = 0;
    let total = 0;
    for (const r of overview.charts.grade_distribution) {
      total += r.total;
      if (r.grade >= passMark) passed += r.total;
    }
    const failed = total - passed;
    const rate = total > 0 ? (passed / total) * 100 : 0;
    return { total, passed, failed, rate };
  }, [overview.charts.grade_distribution, passMark]);

  return (
    <FadeContent className="space-y-5">
      {/* Hero Landing Section (ONLY Start button + live quick threshold demo) */}
      <SpotlightCard
        accentColor="#e4e4e7"
        spotlightColor="rgba(255, 255, 255, 0.07)"
        borderSpotlightColor="rgba(255, 255, 255, 0.28)"
        className="p-6"
      >
        <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-3xl space-y-3">
            <div className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-bold text-white">
              <Sparkles className="h-3.5 w-3.5 text-zinc-200" />
              <span dir="ltr" className="font-mono tracking-wide">
                Overview
              </span>
            </div>

            <h2
              dir="ltr"
              className="text-right text-2xl font-extrabold tracking-tight text-white sm:text-3xl"
            >
              <BlurText>Student Academic Performance Prediction</BlurText>
            </h2>

            <div className="rounded-xl border border-white/15 bg-[#0F1117]/90 p-4 text-sm leading-relaxed text-zinc-100">
              <div className="mb-1 text-xs font-bold text-emerald-300">
                فكرة المشروع وأهدافه والمشكلة التي يحلها
              </div>
              <p>
                كثير من المعلمين يلاحظون ضعف الطالب في نهاية الفصل بعد فوات الأوان. يهدف هذا المشروع إلى{" "}
                <strong className="text-white">
                  التنبؤ بأداء الطلبة وكشف المعرضين للرسوب (G3 أقل من {passMark} من 20)
                </strong>{" "}
                في مرحلتين: مبكراً من بداية الفصل قبل الامتحانات، وبمنتصف الفصل بدقة عالية، لتقديم دعم سريع لكل طالب يحتاج مساعدة.
              </p>
            </div>
          </div>

          <div className="flex w-full shrink-0 flex-col gap-3 lg:w-72">
            <SpecularButton
              type="button"
              variant="silver"
              onClick={() => onNavigate("subjects")}
              className="w-full px-6 py-3 text-base font-bold"
            >
              <span>ابدأ</span>
              <span dir="ltr" className="font-mono text-xs text-zinc-200">
                Start
              </span>
              <ArrowLeft className="h-4 w-4" />
            </SpecularButton>

            {/* Quick Live Interactive Demo right on Overview */}
            <GlassSlider
              label="جرّب تغيير علامة النجاح العامة (G3)"
              min={8}
              max={14}
              value={passMark}
              unit=" / 20"
              accentHex="#34d399"
              onChange={setPassMark}
            />
          </div>
        </div>
      </SpotlightCard>

      {/* 4 Crisp High-Contrast KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <SpotlightCard spotlightColor="rgba(255,255,255,0.07)" className="p-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-zinc-200">عدد الطلاب</span>
            <Users className="h-4 w-4 text-zinc-200" strokeWidth={1.8} />
          </div>
          <div dir="ltr" className="mt-2.5 text-right font-mono text-3xl font-bold text-white">
            <CountUp to={livePass.total} decimals={0} />
          </div>
          <div className="mt-1 font-mono text-xs text-zinc-300">
            {kpis.math_records} Math + {kpis.portuguese_records} Portuguese
          </div>
        </SpotlightCard>

        <SpotlightCard spotlightColor="rgba(16,185,129,0.12)" className="p-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-zinc-200">
              نسبة النجاح (G3 ≥ {passMark})
            </span>
            <CheckCircle2 className="h-4 w-4 text-emerald-400" strokeWidth={1.8} />
          </div>
          <div dir="ltr" className="mt-2.5 text-right font-mono text-3xl font-bold text-emerald-300">
            <CountUp to={livePass.rate} decimals={2} suffix="%" />
          </div>
          <div className="mt-1 text-xs text-zinc-300">
            <span className="font-mono font-bold text-emerald-300">{livePass.passed}</span> ناجح •{" "}
            <span className="font-mono font-bold text-rose-300">{livePass.failed}</span> يحتاج مساعدة
          </div>
        </SpotlightCard>

        <SpotlightCard spotlightColor="rgba(245,158,11,0.12)" className="p-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-zinc-200">دقة الفحص المبكر</span>
            <Activity className="h-4 w-4 text-amber-400" strokeWidth={1.8} />
          </div>
          <div dir="ltr" className="mt-2.5 text-right font-mono text-3xl font-bold text-white">
            <CountUp to={earlyPct} decimals={1} suffix="%" />
          </div>
          <div className="mt-1 text-xs text-zinc-300">
            بداية الفصل (بدون G1 و G2)
          </div>
        </SpotlightCard>

        <SpotlightCard spotlightColor="rgba(16,185,129,0.12)" className="p-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-zinc-200">دقة منتصف الفصل</span>
            <Award className="h-4 w-4 text-emerald-400" strokeWidth={1.8} />
          </div>
          <div dir="ltr" className="mt-2.5 text-right font-mono text-3xl font-bold text-white">
            <CountUp to={kpis.midterm_best_acc_pct} decimals={1} suffix="%" />
          </div>
          <div className="mt-1 text-xs text-zinc-300">
            متوسط الخطأ أقل من علامة من 20
          </div>
        </SpotlightCard>
      </div>

      {/* Bento Grid of the 6 Interactive Modules */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-white">
            الأقسام التفاعلية الـ 6 (اضغط على أي قسم للدخول)
          </h3>
          <span dir="ltr" className="font-mono text-xs text-zinc-300">
            Interactive Modules
          </span>
        </div>

        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
          {MODULES.map((m) => {
            const Icon = m.icon;
            return (
              <SpotlightCard
                key={m.id}
                glare
                accentColor={m.accentHex}
                spotlightColor={`${m.accentHex}20`}
                borderSpotlightColor={`${m.accentHex}66`}
                onClick={() => onNavigate(m.id)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") onNavigate(m.id);
                }}
                className="cursor-pointer p-4 transition-transform duration-200 hover:-translate-y-0.5"
              >
                <div className="flex h-full flex-col justify-between gap-3">
                  <div className="space-y-2.5">
                    <div className="flex items-center justify-between">
                      <span
                        className="flex h-9 w-9 items-center justify-center rounded-xl border"
                        style={{
                          borderColor: `${m.accentHex}55`,
                          backgroundColor: `${m.accentHex}20`,
                        }}
                      >
                        <Icon className="h-4 w-4" style={{ color: m.accentHex }} strokeWidth={1.8} />
                      </span>
                      <span
                        dir="ltr"
                        className="rounded-md border border-white/15 bg-[#0F1117] px-2 py-0.5 font-mono text-[11px] text-zinc-200"
                      >
                        {m.path}
                      </span>
                    </div>

                    <div>
                      <h4 className="text-base font-bold text-white">{m.titleAr}</h4>
                      <p className="mt-1 text-xs leading-relaxed text-zinc-200">{m.descAr}</p>
                    </div>
                  </div>

                  <div className="flex items-center justify-between border-t border-white/10 pt-2.5 text-xs">
                    <span dir="ltr" className="font-mono text-zinc-300">
                      {m.ownerEn}
                    </span>
                    <span
                      className="inline-flex items-center gap-1 font-bold"
                      style={{ color: m.accentHex }}
                    >
                      دخول
                      <ArrowLeft className="h-3.5 w-3.5" />
                    </span>
                  </div>
                </div>
              </SpotlightCard>
            );
          })}
        </div>
      </div>

      {/* Compact General Formula Card */}
      <FormulaCard
        title="القانون العام لحساب النجاح الكلي"
        accentHex="#e4e4e7"
        generalFormula={`Pass Rate (%) = (N_pass / N_total) × 100   |   Pass if G3 ≥ ${passMark}`}
        arabicFormula={`نسبة النجاح (%) = (عدد الطلاب الناجحين ÷ العدد الكلي للطلاب) × 100   —   النجاح إذا كانت G3 ≥ ${passMark}`}
        symbols={[
          { symbol: "G3", meaning: "العلامة النهائية للطالب من 20" },
          { symbol: String(passMark), meaning: "علامة النجاح المختارة حالياً من الشريط" },
          { symbol: "N_pass", meaning: `عدد الناجحين حالياً (${livePass.passed} طالباً)` },
          { symbol: "N_total", meaning: `العدد الكلي (${livePass.total} طالباً)` },
        ]}
        example={`(${livePass.passed} ÷ ${livePass.total}) × 100 = ${livePass.rate.toFixed(2)}% نجاح، و ${livePass.failed} طالباً يحتاجون مساعدة.`}
      />

      {/* Cleanly Aligned English Project Team Grid (RTL card order: Omar -> Shurahbil) */}
      <footer
        dir="rtl"
        className="rounded-2xl border border-white/15 bg-[#161922]/85 p-5 backdrop-blur-xl"
      >
        <div className="mb-3.5 flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-2.5">
          <div dir="ltr" className="text-sm font-bold tracking-wide text-white">
            Project Team (7 Members)
          </div>
          <div dir="ltr" className="text-xs text-zinc-300">
            Data Mining ({overview.course.course_code}, Sec {overview.course.section}) • {overview.course.instructor_en}
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-7">
          {TEAM_EN.map((t) => {
            const Icon = t.icon;
            const clickable = Boolean(t.tabId);
            return (
              <SpotlightCard
                key={t.id}
                glare
                accentColor={t.accent}
                spotlightColor={`${t.accent}24`}
                borderSpotlightColor={`${t.accent}70`}
                onClick={t.tabId ? () => onNavigate(t.tabId!) : undefined}
                role={clickable ? "button" : undefined}
                tabIndex={clickable ? 0 : undefined}
                onKeyDown={
                  t.tabId
                    ? (e) => {
                        if (e.key === "Enter" || e.key === " ") onNavigate(t.tabId!);
                      }
                    : undefined
                }
                className={`aspect-square min-h-[160px] p-3.5 transition-transform duration-200 ${
                  clickable ? "cursor-pointer hover:-translate-y-0.5" : ""
                }`}
              >
                <div className="flex h-full w-full flex-col items-center justify-center gap-2 text-center">
                  <span
                    className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border"
                    style={{
                      borderColor: `${t.accent}55`,
                      backgroundColor: `${t.accent}1f`,
                    }}
                  >
                    <Icon className="h-4 w-4" style={{ color: t.accent }} strokeWidth={1.8} />
                  </span>

                  <div dir="ltr" className="text-xs font-bold leading-snug text-white">
                    {t.name}
                  </div>

                  <span
                    dir="ltr"
                    className="inline-block rounded-md border px-2.5 py-0.5 font-mono text-xs font-bold tabular-nums"
                    style={{
                      borderColor: `${t.accent}55`,
                      backgroundColor: `${t.accent}18`,
                      color: t.accent,
                    }}
                  >
                    {t.id}
                  </span>

                  <div
                    dir="ltr"
                    className="text-[11px] font-semibold leading-tight opacity-95"
                    style={{ color: t.accent }}
                  >
                    {t.role}
                  </div>
                </div>
              </SpotlightCard>
            );
          })}
        </div>
      </footer>
    </FadeContent>
  );
}
