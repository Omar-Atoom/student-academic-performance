// * ============================================================
// * ML Engine (TypeScript): محرك التنبؤ الفوري داخل الباك إند
// * Runs Logistic Regression (fail risk %) + 3-Tier Classifier + Ridge (G3)
// * using trained weights exported by Python into web_bundle.json.
// * ============================================================
import webBundle from "@/data/web_bundle.json";

// * ------------------------------------------------------------
// * 1. مدخلات الطالب والقيم الافتراضية (Input Schema & Defaults)
// * ------------------------------------------------------------
export interface StudentFeaturesInput {
  scenario?: "early" | "midterm";
  subject?: string;
  age?: number;
  studytime?: number;
  failures?: number;
  absences?: number;
  higher?: string;
  schoolsup?: string;
  G1?: number;
  G2?: number;
  school?: string;
  sex?: string;
  address?: string;
  famsize?: string;
  Pstatus?: string;
  Medu?: number;
  Fedu?: number;
  Mjob?: string;
  Fjob?: string;
  reason?: string;
  guardian?: string;
  traveltime?: number;
  famsup?: string;
  paid?: string;
  activities?: string;
  nursery?: string;
  internet?: string;
  romantic?: string;
  famrel?: number;
  freetime?: number;
  goout?: number;
  Dalc?: number;
  Walc?: number;
  health?: number;
}

const DEFAULTS: Required<Omit<StudentFeaturesInput, "scenario">> = {
  subject: "Math",
  age: 17,
  studytime: 2,
  failures: 0,
  absences: 4,
  higher: "yes",
  schoolsup: "no",
  G1: 10,
  G2: 10,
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

interface ExportedScenarioModel {
  include_midterm: boolean;
  numeric_cols: string[];
  num_means: number[];
  num_scales: number[];
  categorical_cols: string[];
  ohe_categories: string[][];
  binary: { coef: number[]; intercept: number };
  tier3: { classes: string[]; coef: number[][]; intercept: number[] };
  regression: { coef: number[]; intercept: number };
}

// * ------------------------------------------------------------
// * 2. هندسة الخصائص المشتقة (Feature Engineering — 6 Early + 3 Midterm)
// * ------------------------------------------------------------
function buildFeatureDict(raw: StudentFeaturesInput, includeMidterm: boolean): Record<string, string | number> {
  const s = { ...DEFAULTS, ...raw };
  const isYes = (v: string) => (String(v).toLowerCase() === "yes" ? 1 : 0);

  const feat: Record<string, string | number> = {
    ...s,
    parent_edu_avg: (Number(s.Medu) + Number(s.Fedu)) / 2.0,
    alcohol_avg: (Number(s.Dalc) + Number(s.Walc)) / 2.0,
    has_prior_failures: Number(s.failures) > 0 ? 1 : 0,
    high_absences: Number(s.absences) >= 10 ? 1 : 0,
    support_count: isYes(s.schoolsup) + isYes(s.famsup) + isYes(s.paid),
    study_to_goout_ratio: Number(s.studytime) / (Number(s.goout) + 1.0),
  };

  if (includeMidterm) {
    feat.avg_prior_grade = (Number(s.G1) + Number(s.G2)) / 2.0;
    feat.grade_trend = Number(s.G2) - Number(s.G1);
    feat.has_zero_prior = Number(s.G1) === 0 || Number(s.G2) === 0 ? 1 : 0;
  }
  return feat;
}

// * ------------------------------------------------------------
// * 3. التقييس والترميز (StandardScaler + One-Hot Encoding)
// * ------------------------------------------------------------
function transformVector(feat: Record<string, string | number>, model: ExportedScenarioModel): number[] {
  const vec: number[] = [];

  for (let i = 0; i < model.numeric_cols.length; i++) {
    const col = model.numeric_cols[i];
    const val = Number(feat[col] ?? 0);
    const scale = model.num_scales[i] || 1;
    vec.push((val - model.num_means[i]) / scale);
  }

  for (let i = 0; i < model.categorical_cols.length; i++) {
    const col = model.categorical_cols[i];
    const val = String(feat[col] ?? "");
    const cats = model.ohe_categories[i];
    for (const c of cats) {
      vec.push(val === c ? 1 : 0);
    }
  }
  return vec;
}

function dot(a: number[], b: number[]): number {
  let sum = 0;
  for (let i = 0; i < a.length; i++) {
    sum += a[i] * b[i];
  }
  return sum;
}

// * ------------------------------------------------------------
// * 4. محرك التوصيات التربوية (Advisor Recommendations)
// * ------------------------------------------------------------
export function buildRecommendations(input: StudentFeaturesInput, predG3: number, riskProb: number): string[] {
  const s = { ...DEFAULTS, ...input };
  const recs: string[] = [];
  if (Number(s.failures) >= 1) {
    recs.push("Prior class failures detected: assign peer tutoring and review core concepts.");
  }
  if (Number(s.absences) >= 10) {
    recs.push("High absences (>=10): send attendance alert and schedule an advisor check-in.");
  }
  if (Number(s.studytime) <= 1) {
    recs.push("Low weekly study time (<2h): create a guided 4-6h weekly study schedule.");
  }
  if (String(s.higher).toLowerCase() === "no") {
    recs.push("Low higher-education motivation: provide career & academic mentoring.");
  }
  if (String(s.schoolsup).toLowerCase() === "no" && riskProb >= 0.45) {
    recs.push("Recommend enrolling in extra school educational support immediately.");
  }
  if (recs.length === 0) {
    if (predG3 >= 14) {
      recs.push("Strong performance expected: encourage enrichment or advanced coursework.");
    } else {
      recs.push("Steady performance: maintain study habits and monitor upcoming quizzes.");
    }
  }
  return recs;
}

// * ------------------------------------------------------------
// * 5. التنبؤ الفوري: الانحدار اللوجستي و Ridge (Logistic Sigmoid + Ridge G3)
// * ------------------------------------------------------------
export function predictSingle(input: StudentFeaturesInput) {
  const scenario = input.scenario === "midterm" ? "midterm" : "early";
  const model = webBundle.models[scenario] as ExportedScenarioModel;
  const feat = buildFeatureDict(input, model.include_midterm);
  const vec = transformVector(feat, model);

  // Binary logistic regression probability of at_risk == 1
  const logit = dot(vec, model.binary.coef) + model.binary.intercept;
  const riskProb = 1 / (1 + Math.exp(-logit));

  // 3-tier multinomial logistic regression
  const logits = model.tier3.classes.map((_, idx) => dot(vec, model.tier3.coef[idx]) + model.tier3.intercept[idx]);
  let bestIdx = 0;
  for (let i = 1; i < logits.length; i++) {
    if (logits[i] > logits[bestIdx]) bestIdx = i;
  }
  const riskTier = model.tier3.classes[bestIdx] as "High Risk" | "Medium Risk" | "Low Risk";

  // Ridge regression for G3 clipped to [0, 20]
  const rawG3 = dot(vec, model.regression.coef) + model.regression.intercept;
  const predG3 = Math.max(0, Math.min(20, rawG3));

  return {
    scenario,
    pred_g3: Number(predG3.toFixed(2)),
    risk_prob: Number(riskProb.toFixed(4)),
    risk_pct: Number((riskProb * 100).toFixed(1)),
    risk_tier: riskTier,
    passed_pred: predG3 >= 10,
    recommendations: buildRecommendations(input, predG3, riskProb),
  };
}
