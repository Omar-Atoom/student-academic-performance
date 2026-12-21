"use client";
// * ============================================================
// * App Shell: الهيكل الرئيسي للفرونت إند (Next.js App Router)
// * Coordinates Overview + 6 interactive modules, state, API calls & Dock
// * ============================================================

import React, { useEffect, useState } from "react";
import {
  GraduationCap,
  Home,
  BookOpen,
  AlertTriangle,
  Target,
  ShieldCheck,
  Layers,
  FileSpreadsheet,
  RefreshCw,
  AlertCircle,
} from "lucide-react";
import {
  getOverview,
  getInsights,
  predictStudent,
  runSampleBatch,
  uploadBatchCsv,
  type OverviewResponse,
  type InsightsResponse,
  type PredictPayload,
  type PredictResponse,
  type BatchResponse,
} from "@/lib/api";
import { AnimatedTabs } from "@/components/ui/AnimatedTabs";
import { ShinyText } from "@/components/ui/ShinyText";
import { SpecularButton } from "@/components/ui/SpecularButton";
import { SkeletonGrid } from "@/components/ui/GlassControls";
import { FloatingDock, type DockItem } from "@/components/ui/FloatingDock";
import { ClickSpark } from "@/components/ui/ClickSpark";
import { OverviewTab } from "@/components/dashboard/OverviewTab";
import { SubjectsTab } from "@/components/dashboard/SubjectsTab";
import { RiskFactorsTab } from "@/components/dashboard/RiskFactorsTab";
import { PredictTab } from "@/components/dashboard/PredictTab";
import { QualityAbsencesTab } from "@/components/dashboard/QualityAbsencesTab";
import { GroupsTab } from "@/components/dashboard/GroupsTab";
import { ModelsTab } from "@/components/dashboard/ModelsTab";

// * ------------------------------------------------------------
// * 1. توجيه التبويبات والألوان (Tab Routing & Accent Palette)
// * ------------------------------------------------------------
type TabKey =
  | "home"
  | "subjects"
  | "reasons"
  | "early"
  | "absences"
  | "groups"
  | "midterm";

const TAB_ACCENT: Record<TabKey, string> = {
  home: "#e4e4e7",
  subjects: "#0ea5e9",
  reasons: "#f43f5e",
  early: "#f59e0b",
  absences: "#8b5cf6",
  groups: "#3b82f6",
  midterm: "#10b981",
};

const DOCK_ITEMS: DockItem<TabKey>[] = [
  { id: "home", label: "Overview", icon: Home, accentHex: "#e4e4e7" },
  { id: "subjects", label: "البيانات والمواد", icon: BookOpen, accentHex: "#0ea5e9" },
  { id: "reasons", label: "أسباب الرسوب", icon: AlertTriangle, accentHex: "#f43f5e" },
  { id: "early", label: "الفحص المبكر", icon: Target, accentHex: "#f59e0b" },
  { id: "absences", label: "الغيابات والجودة", icon: ShieldCheck, accentHex: "#8b5cf6" },
  { id: "groups", label: "مجموعات الطلبة", icon: Layers, accentHex: "#3b82f6" },
  { id: "midterm", label: "منتصف الفصل و CSV", icon: FileSpreadsheet, accentHex: "#10b981" },
];

// * ------------------------------------------------------------
// * 2. النماذج الافتراضية وأمثلة العرض (Default Forms & 3 Demo Presets)
// * ------------------------------------------------------------
const DEFAULT_EARLY_FORM: PredictPayload = {
  scenario: "early",
  subject: "Math",
  age: 17,
  studytime: 2,
  failures: 0,
  absences: 4,
  higher: "yes",
  schoolsup: "no",
  G1: 11,
  G2: 11,
  school: "GP",
  sex: "F",
  address: "U",
  famsize: "GT3",
  Pstatus: "T",
  Medu: 2,
  Fedu: 2,
  Mjob: "other",
  Fjob: "other",
  reason: "course",
  guardian: "mother",
  traveltime: 1,
  famsup: "yes",
  paid: "no",
  activities: "yes",
  nursery: "yes",
  internet: "yes",
  romantic: "no",
  famrel: 4,
  freetime: 3,
  goout: 3,
  Dalc: 1,
  Walc: 2,
  health: 4,
};

const DEFAULT_MIDTERM_FORM: PredictPayload = {
  ...DEFAULT_EARLY_FORM,
  scenario: "midterm",
  subject: "Portuguese",
  age: 16,
  studytime: 3,
  failures: 0,
  absences: 2,
  G1: 14,
  G2: 15,
};

const PRESETS: Record<"strong" | "average" | "risk", Partial<PredictPayload>> = {
  strong: {
    subject: "Portuguese",
    age: 16,
    studytime: 4,
    failures: 0,
    absences: 2,
    higher: "yes",
    schoolsup: "no",
    G1: 16,
    G2: 17,
  },
  average: {
    subject: "Math",
    age: 17,
    studytime: 2,
    failures: 0,
    absences: 4,
    higher: "yes",
    schoolsup: "no",
    G1: 11,
    G2: 11,
  },
  risk: {
    subject: "Math",
    age: 18,
    studytime: 1,
    failures: 2,
    absences: 16,
    higher: "no",
    schoolsup: "no",
    G1: 6,
    G2: 5,
  },
};

// * ------------------------------------------------------------
// * 3. الحالة وتحميل البيانات الأولية (State & Initial Data Loader)
// * ------------------------------------------------------------
export default function DashboardPage() {
  const [tab, setTab] = useState<TabKey>("home");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [overview, setOverview] = useState<OverviewResponse | null>(null);
  const [insights, setInsights] = useState<InsightsResponse | null>(null);

  const [earlyForm, setEarlyForm] = useState<PredictPayload>(DEFAULT_EARLY_FORM);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [predictingEarly, setPredictingEarly] = useState(false);
  const [earlyPrediction, setEarlyPrediction] = useState<PredictResponse | null>(null);

  const [midForm, setMidForm] = useState<PredictPayload>(DEFAULT_MIDTERM_FORM);
  const [predictingMid, setPredictingMid] = useState(false);
  const [midPrediction, setMidPrediction] = useState<PredictResponse | null>(null);

  const [batchScenario, setBatchScenario] = useState<"early" | "midterm">("early");
  const [batchLoading, setBatchLoading] = useState(false);
  const [batchResult, setBatchResult] = useState<BatchResponse | null>(null);
  const [actionNotice, setActionNotice] = useState<string | null>(null);

  async function loadInitialData() {
    setLoading(true);
    setError(null);
    try {
      const params =
        typeof window !== "undefined"
          ? new URLSearchParams(window.location.search)
          : new URLSearchParams();

      const tabParam = params.get("tab");
      if (
        tabParam === "home" ||
        tabParam === "overview" ||
        tabParam === "subjects" ||
        tabParam === "reasons" ||
        tabParam === "early" ||
        tabParam === "absences" ||
        tabParam === "groups" ||
        tabParam === "midterm"
      ) {
        setTab(tabParam === "overview" ? "home" : tabParam);
      }

      const presetParam = params.get("preset");
      const initEarlyForm: PredictPayload = {
        ...DEFAULT_EARLY_FORM,
        ...(presetParam === "strong" ||
        presetParam === "average" ||
        presetParam === "risk"
          ? PRESETS[presetParam]
          : {}),
        scenario: "early",
      };
      setEarlyForm(initEarlyForm);

      const [ov, ins] = await Promise.all([
        getOverview(),
        getInsights(),
      ]);
      setOverview(ov);
      setInsights(ins);

      const [ePred, mPred] = await Promise.all([
        predictStudent(initEarlyForm),
        predictStudent(DEFAULT_MIDTERM_FORM),
      ]);
      setEarlyPrediction(ePred);
      setMidPrediction(mPred);

      if (params.get("runbatch") === "1") {
        const bRes = await runSampleBatch("early");
        setBatchResult(bRes);
      }
    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "Could not reach the application API."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadInitialData();
  }, []);

  // * ------------------------------------------------------------
  // * 4. معالجات التنبؤ وفحص الـ CSV (Prediction & CSV Batch Handlers)
  // * ------------------------------------------------------------
  async function handlePredictEarly(nextForm?: PredictPayload) {
    const payload: PredictPayload = { ...(nextForm || earlyForm), scenario: "early" };
    setPredictingEarly(true);
    setActionNotice(null);
    try {
      const res = await predictStudent(payload);
      setEarlyPrediction(res);
    } catch (e) {
      setActionNotice(e instanceof Error ? e.message : "تعذّر حساب التنبؤ حالياً.");
    } finally {
      setPredictingEarly(false);
    }
  }

  async function handlePredictMidterm() {
    const payload: PredictPayload = { ...midForm, scenario: "midterm" };
    setPredictingMid(true);
    setActionNotice(null);
    try {
      const res = await predictStudent(payload);
      setMidPrediction(res);
    } catch (e) {
      setActionNotice(e instanceof Error ? e.message : "تعذّر حساب التنبؤ حالياً.");
    } finally {
      setPredictingMid(false);
    }
  }

  function applyEarlyPreset(key: "strong" | "average" | "risk") {
    const updated: PredictPayload = { ...earlyForm, ...PRESETS[key], scenario: "early" };
    setEarlyForm(updated);
    handlePredictEarly(updated);
  }

  async function handleRunSampleBatch() {
    setBatchLoading(true);
    setActionNotice(null);
    try {
      const res = await runSampleBatch(batchScenario);
      setBatchResult(res);
    } catch (e) {
      setActionNotice(e instanceof Error ? e.message : "تعذّر تشغيل العيّنة.");
    } finally {
      setBatchLoading(false);
    }
  }

  async function handleUploadCsv(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setBatchLoading(true);
    setActionNotice(null);
    try {
      const res = await uploadBatchCsv(file, batchScenario);
      setBatchResult(res);
    } catch (err) {
      setActionNotice(err instanceof Error ? err.message : "تعذّر قراءة ملف CSV.");
    } finally {
      setBatchLoading(false);
    }
  }

  function downloadSampleTemplateCsv() {
    const headers = [
      "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
      "Mjob", "Fjob", "reason", "guardian", "traveltime", "studytime", "failures",
      "schoolsup", "famsup", "paid", "activities", "nursery", "higher", "internet",
      "romantic", "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences",
      "G1", "G2", "subject",
    ];
    const rows = [
      ["GP", "F", 16, "U", "GT3", "T", 4, 4, "teacher", "services", "course", "mother", 1, 4, 0, "no", "yes", "no", "yes", "yes", "yes", "yes", "no", 4, 2, 2, 1, 1, 5, 2, 16, 17, "Portuguese"],
      ["GP", "M", 17, "U", "GT3", "T", 2, 2, "other", "other", "course", "mother", 1, 2, 0, "no", "yes", "no", "yes", "yes", "yes", "yes", "no", 4, 3, 3, 1, 2, 4, 4, 11, 11, "Math"],
      ["MS", "M", 18, "R", "LE3", "T", 1, 1, "at_home", "other", "other", "mother", 2, 1, 2, "no", "no", "no", "no", "no", "no", "no", "yes", 3, 4, 5, 3, 4, 3, 16, 6, 5, "Math"],
      ["GP", "F", 17, "U", "GT3", "T", 3, 3, "services", "other", "home", "mother", 1, 3, 0, "no", "yes", "yes", "yes", "yes", "yes", "yes", "no", 4, 3, 2, 1, 1, 5, 0, 14, 15, "Portuguese"],
      ["MS", "M", 19, "R", "GT3", "A", 1, 2, "other", "other", "course", "other", 3, 1, 1, "no", "no", "no", "no", "yes", "no", "yes", "yes", 3, 4, 4, 2, 3, 4, 12, 8, 7, "Math"],
    ];
    const csv = [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "sample_students_template.csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  function downloadBatchCsv() {
    if (!batchResult) return;
    const headers = [
      "row_num", "subject", "age", "failures", "absences", "G1", "G2", "pred_G3", "risk_pct", "risk_tier",
    ];
    const lines = [
      headers.join(","),
      ...batchResult.rows.map((r) =>
        headers.map((h) => r[h as keyof typeof r] ?? "").join(",")
      ),
    ];
    const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "student_risk_predictions.csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  if (loading) return <SkeletonGrid />;

  if (error || !overview || !insights) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center p-6 text-center">
        <div className="max-w-lg rounded-2xl border border-rose-500/30 bg-zinc-900/75 p-6 shadow-2xl backdrop-blur-xl">
          <div className="mx-auto mb-3 flex h-11 w-11 items-center justify-center rounded-xl border border-rose-500/30 bg-rose-500/15 text-rose-300">
            <AlertCircle className="h-5 w-5" />
          </div>
          <h2 className="text-lg font-bold text-white">Backend Connection Pending</h2>
          <p className="mt-2 text-sm text-zinc-400">{error}</p>
          <div className="mt-5 flex justify-center">
            <SpecularButton type="button" onClick={loadInitialData}>
              <RefreshCw className="h-4 w-4" />
              Retry Connection
            </SpecularButton>
          </div>
        </div>
      </div>
    );
  }

  // * ------------------------------------------------------------
  // * 5. الشريط العلوي، الـ Floating Dock، وعرض التبويب النشط (Shell & Renderer)
  // * ------------------------------------------------------------
  return (
    <ClickSpark color={TAB_ACCENT[tab]}>
      <FloatingDock items={DOCK_ITEMS} activeId={tab} onSelect={setTab} />

      <div className="min-h-screen pb-24 lg:pb-10 lg:pr-[76px]">
        {/* Sticky Obsidian Glass Top Shell */}
        <header className="sticky top-0 z-30 border-b border-white/15 bg-[#0F1117]/90 backdrop-blur-xl">
          <div className="mx-auto max-w-7xl px-4 py-3.5 sm:px-6">
            <div className="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
              <button
                type="button"
                onClick={() => setTab("home")}
                className="flex items-center gap-3 text-right"
              >
                <span
                  className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border transition-colors"
                  style={{
                    borderColor: `${TAB_ACCENT[tab]}55`,
                    backgroundColor: `${TAB_ACCENT[tab]}1c`,
                  }}
                >
                  <GraduationCap
                    className="h-5 w-5"
                    style={{ color: TAB_ACCENT[tab] }}
                    strokeWidth={1.8}
                  />
                </span>
                <div>
                  <h1 className="text-sm font-bold leading-snug sm:text-lg">
                    <ShinyText variant="hero">
                      Student Academic Performance Prediction
                    </ShinyText>
                  </h1>
                  <p dir="ltr" className="text-right text-xs text-zinc-300">
                    Data Mining ({overview.course.course_code}, Sec {overview.course.section}) • {overview.course.instructor_en}
                  </p>
                </div>
              </button>
            </div>

            {/* Unified Navigation: Overview (Home) + 6 Interactive Tabs */}
            <nav aria-label="Module navigation" className="mt-3">
              <AnimatedTabs
                layoutId="activeModuleTab"
                activeTab={tab}
                onChange={setTab}
                tabs={DOCK_ITEMS}
              />
            </nav>
          </div>
        </header>

        {/* Main Workspace */}
        <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
          {actionNotice && (
            <div
              role="alert"
              className="mb-4 flex items-center justify-between gap-3 rounded-xl border border-amber-500/35 bg-amber-500/10 px-4 py-2.5 text-xs font-semibold text-amber-200"
            >
              <span>{actionNotice}</span>
              <button
                type="button"
                onClick={() => setActionNotice(null)}
                className="rounded-md border border-amber-500/30 px-2 py-0.5 text-[11px] hover:bg-amber-500/20"
              >
                إغلاق
              </button>
            </div>
          )}
          {tab === "home" && (
            <OverviewTab
              overview={overview}
              onNavigate={(target) => setTab(target)}
            />
          )}

          {tab === "subjects" && (
            <SubjectsTab overview={overview} insights={insights} />
          )}

          {tab === "reasons" && <RiskFactorsTab overview={overview} />}

          {tab === "early" && (
            <PredictTab
              form={earlyForm}
              setForm={setEarlyForm}
              showAdvanced={showAdvanced}
              setShowAdvanced={setShowAdvanced}
              predicting={predictingEarly}
              prediction={earlyPrediction}
              onApplyPreset={applyEarlyPreset}
              onPredict={handlePredictEarly}
            />
          )}

          {tab === "absences" && (
            <QualityAbsencesTab overview={overview} insights={insights} />
          )}

          {tab === "groups" && <GroupsTab insights={insights} />}

          {tab === "midterm" && (
            <ModelsTab
              insights={insights}
              midForm={midForm}
              setMidForm={setMidForm}
              midPredicting={predictingMid}
              midPrediction={midPrediction}
              onPredictMidterm={handlePredictMidterm}
              batchScenario={batchScenario}
              setBatchScenario={setBatchScenario}
              batchLoading={batchLoading}
              batchResult={batchResult}
              onRunSampleBatch={handleRunSampleBatch}
              onUploadCsv={handleUploadCsv}
              onDownloadSampleTemplateCsv={downloadSampleTemplateCsv}
              onDownloadBatchCsv={downloadBatchCsv}
            />
          )}
        </main>
      </div>
    </ClickSpark>
  );
}
