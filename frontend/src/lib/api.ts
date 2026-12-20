// * ============================================================
// * API Client: جسر الاتصال بين الفرونت إند ونقاط الـ API
// * API-first with automatic retry + seamless local ML fallback
// * so the platform never fails with "Failed to fetch" on weak Wi-Fi.
// * ============================================================
import webBundle from "@/data/web_bundle.json";
import { parseJsonSafe, resolveApiBase } from "./apiBase";
import { predictSingle, type StudentFeaturesInput } from "./ml";

// * ------------------------------------------------------------
// * 1. عقود البيانات (Data Contracts / TypeScript Interfaces)
// * ------------------------------------------------------------
export interface OverviewResponse {
  course: Record<string, string>;
  team: Array<{ idx: number; name_en: string; name_ar: string; student_id: string }>;
  kpis: {
    total_records: number;
    math_records: number;
    portuguese_records: number;
    shared_student_pairs: number;
    pass_rate_pct: number;
    fail_at_risk_count: number;
    early_best_auc: number;
    midterm_best_acc_pct: number;
    midterm_best_auc: number;
    midterm_best_r2: number;
  };
  charts: {
    grade_distribution: Array<{ grade: number; math: number; portuguese: number; total: number }>;
    failure_by_prior: Array<{ failures: string; fail_rate_pct: number; students: number }>;
    study_vs_g3: Array<{ studytime: string; wants_higher_yes: number; wants_higher_no: number }>;
  };
}

export interface InsightsResponse {
  taxonomy: Array<{ attribute: string; ch02_type: string; domain: string; description: string }>;
  outliers: Array<{
    attribute: string;
    Q1: number;
    Q3: number;
    IQR: number;
    upper_fence_1_5x: number;
    outlier_count_1_5x: number;
    outlier_pct_1_5x: number;
  }>;
  personas: Array<{
    persona_label: string;
    short_name: string;
    count: number;
    pct_of_total: number;
    mean_G3: number;
    fail_rate_pct: number;
    mean_failures: number;
    mean_absences: number;
  }>;
  rules: Array<{
    antecedent: string;
    consequent: string;
    support: number;
    confidence: number;
    lift: number;
  }>;
  binary_models: Array<{
    scenario_short: string;
    model: string;
    accuracy: number;
    f1_at_risk: number;
    roc_auc: number;
  }>;
  regression_models: Array<{
    scenario_short: string;
    model: string;
    mae: number;
    rmse: number;
    r2: number;
  }>;
  feature_importance: {
    early: Array<{ feature: string; importance: number }>;
    midterm: Array<{ feature: string; importance: number }>;
  };
}

export interface PredictPayload {
  scenario: "early" | "midterm";
  subject: "Math" | "Portuguese";
  age: number;
  studytime: number;
  failures: number;
  absences: number;
  higher: "yes" | "no";
  schoolsup: "yes" | "no";
  G1: number;
  G2: number;
  school: "GP" | "MS";
  sex: "F" | "M";
  address: "U" | "R";
  famsize: "GT3" | "LE3";
  Pstatus: "T" | "A";
  Medu: number;
  Fedu: number;
  Mjob: "at_home" | "health" | "other" | "services" | "teacher";
  Fjob: "at_home" | "health" | "other" | "services" | "teacher";
  reason: "course" | "home" | "reputation" | "other";
  guardian: "mother" | "father" | "other";
  traveltime: number;
  famsup: "yes" | "no";
  paid: "yes" | "no";
  activities: "yes" | "no";
  nursery: "yes" | "no";
  internet: "yes" | "no";
  romantic: "yes" | "no";
  famrel: number;
  freetime: number;
  goout: number;
  Dalc: number;
  Walc: number;
  health: number;
}

export interface PredictResponse {
  scenario: string;
  pred_g3: number;
  risk_prob: number;
  risk_pct: number;
  risk_tier: "High Risk" | "Medium Risk" | "Low Risk";
  passed_pred: boolean;
  recommendations: string[];
}

export interface BatchResponse {
  scenario: string;
  total_students: number;
  high_risk_count: number;
  mean_pred_g3: number;
  rows: Array<{
    row_num: number;
    subject: string;
    age: number;
    failures: number;
    absences: number;
    G1: number | null;
    G2: number | null;
    pred_G3: number;
    risk_pct: number;
    risk_tier: string;
  }>;
}

// * ------------------------------------------------------------
// * 2. دالة الاتصال الأساسية مع إعادة المحاولة التلقائية (Base Fetch + Retry)
// * ------------------------------------------------------------
const MAX_LOCAL_CSV_BYTES = 2 * 1024 * 1024;
const MAX_LOCAL_CSV_ROWS = 5000;

function isNetworkError(err: unknown): boolean {
  if (!(err instanceof Error)) return false;
  return (
    err.name === "AbortError" ||
    err.name === "TypeError" ||
    /failed to fetch|networkerror|load failed|timeout|انتهت مهلة الاتصال/i.test(
      err.message
    )
  );
}

async function apiFetchOnce<T>(path: string, init?: RequestInit): Promise<T> {
  const base = resolveApiBase();
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15_000);
  try {
    const res = await fetch(`${base}${path}`, {
      ...init,
      cache: "no-store",
      signal: controller.signal,
    });
    return await parseJsonSafe<T>(res);
  } catch (err) {
    if (err instanceof Error && err.name === "AbortError") {
      throw new Error("انتهت مهلة الاتصال بالخادم (15s). حاول مرة أخرى.");
    }
    throw err;
  } finally {
    clearTimeout(timeout);
  }
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  try {
    return await apiFetchOnce<T>(path, init);
  } catch (err) {
    if (isNetworkError(err)) {
      await new Promise((r) => setTimeout(r, 400));
      return await apiFetchOnce<T>(path, init);
    }
    throw err;
  }
}

function scoreRowsLocally(
  rawRows: StudentFeaturesInput[],
  scenario: "early" | "midterm"
): BatchResponse {
  const rows = rawRows.map((row, idx) => {
    const pred = predictSingle({ ...row, scenario });
    return {
      row_num: idx + 1,
      subject: String(row.subject ?? "Math"),
      age: Number(row.age ?? 17),
      failures: Number(row.failures ?? 0),
      absences: Number(row.absences ?? 0),
      G1: row.G1 !== undefined && row.G1 !== null ? Number(row.G1) : null,
      G2: row.G2 !== undefined && row.G2 !== null ? Number(row.G2) : null,
      pred_G3: Number(pred.pred_g3.toFixed(1)),
      risk_pct: pred.risk_pct,
      risk_tier: pred.risk_tier,
    };
  });

  const highRiskCount = rows.filter((r) => r.risk_pct >= 50).length;
  const meanPredG3 = Number(
    (
      rows.reduce((acc, r) => acc + r.pred_G3, 0) / Math.max(rows.length, 1)
    ).toFixed(2)
  );

  return {
    scenario,
    total_students: rows.length,
    high_risk_count: highRiskCount,
    mean_pred_g3: meanPredG3,
    rows,
  };
}

function parseCsvAndScoreLocally(
  csvText: string,
  scenario: "early" | "midterm"
): BatchResponse {
  const lines = csvText.split(/\r?\n/).filter((l) => l.trim().length > 0);
  if (lines.length < 2) {
    throw new Error("CSV file is empty");
  }
  const delim = lines[0].includes(";") ? ";" : ",";
  const headers = lines[0]
    .split(delim)
    .map((h) => h.trim().replace(/^"|"$/g, ""));

  const dataLines = lines.slice(1);
  if (dataLines.length > MAX_LOCAL_CSV_ROWS) {
    throw new Error("Too many rows (max 5,000)");
  }

  const numFields = new Set([
    "age",
    "Medu",
    "Fedu",
    "traveltime",
    "studytime",
    "failures",
    "famrel",
    "freetime",
    "goout",
    "Dalc",
    "Walc",
    "health",
    "absences",
    "G1",
    "G2",
  ]);

  const parsed: StudentFeaturesInput[] = dataLines.map((line) => {
    const vals = line.split(delim).map((v) => v.trim().replace(/^"|"$/g, ""));
    const typed: Record<string, unknown> = { scenario };
    headers.forEach((h, i) => {
      const v = vals[i] ?? "";
      typed[h] = numFields.has(h) && v !== "" ? Number(v) : v;
    });
    return typed as StudentFeaturesInput;
  });

  return scoreRowsLocally(parsed, scenario);
}

// * ------------------------------------------------------------
// * 3. دوال استدعاء نقاط الـ API مع بديل محلي فوري عند ضعف الإنترنت
// * ------------------------------------------------------------
export async function getOverview(): Promise<OverviewResponse> {
  try {
    return await apiFetch<OverviewResponse>("/api/overview");
  } catch (err) {
    if (isNetworkError(err)) {
      return webBundle.overview as OverviewResponse;
    }
    throw err;
  }
}

export async function getInsights(): Promise<InsightsResponse> {
  try {
    return await apiFetch<InsightsResponse>("/api/insights");
  } catch (err) {
    if (isNetworkError(err)) {
      return webBundle.insights as InsightsResponse;
    }
    throw err;
  }
}

export async function predictStudent(
  payload: PredictPayload
): Promise<PredictResponse> {
  try {
    return await apiFetch<PredictResponse>("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  } catch (err) {
    if (isNetworkError(err)) {
      return predictSingle(payload);
    }
    throw err;
  }
}

export async function runSampleBatch(
  scenario: "early" | "midterm"
): Promise<BatchResponse> {
  try {
    return await apiFetch<BatchResponse>(
      `/api/batch/sample?scenario=${scenario}`,
      { method: "POST" }
    );
  } catch (err) {
    if (isNetworkError(err)) {
      return scoreRowsLocally(
        webBundle.sample_batch as StudentFeaturesInput[],
        scenario
      );
    }
    throw err;
  }
}

export async function uploadBatchCsv(
  file: File,
  scenario: "early" | "midterm"
): Promise<BatchResponse> {
  if (file.size > MAX_LOCAL_CSV_BYTES) {
    throw new Error("CSV file too large (max 2MB)");
  }
  const form = new FormData();
  form.append("file", file);
  form.append("scenario", scenario);
  try {
    return await apiFetch<BatchResponse>("/api/batch", {
      method: "POST",
      body: form,
    });
  } catch (err) {
    if (isNetworkError(err)) {
      const csvText = await file.text();
      return parseCsvAndScoreLocally(csvText, scenario);
    }
    throw err;
  }
}
