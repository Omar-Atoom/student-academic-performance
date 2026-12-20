// * ============================================================
// * University Scale Helper: محوّل مقياس الجامعة الشفاف
// * Converts between University scale (Mid 30 + Participation 30 + Final 40 = 100, Pass 50)
// * and the underlying UCI dataset scale (G1/G2/G3: 0–20, Pass 10).
// * Note: Never modifies UCI data or trained model weights.
// * ============================================================

export const UNI_MID_MAX = 30;
export const UNI_PART_MAX = 30;
export const UNI_FINAL_MAX = 40;
export const UNI_TOTAL_MAX = 100;
export const UNI_PASS_MARK = 50;

function clamp(value: number, min: number, max: number): number {
  if (!Number.isFinite(value)) return min;
  return Math.max(min, Math.min(max, value));
}

export function midToG1(mid30: number): number {
  const clamped = clamp(mid30, 0, UNI_MID_MAX);
  return Number(((clamped / UNI_MID_MAX) * 20).toFixed(2));
}

export function partToG2(part30: number): number {
  const clamped = clamp(part30, 0, UNI_PART_MAX);
  return Number(((clamped / UNI_PART_MAX) * 20).toFixed(2));
}

export function g1ToMid30(g1: number): number {
  const clamped = clamp(g1, 0, 20);
  return Number(((clamped / 20) * UNI_MID_MAX).toFixed(1));
}

export function g2ToPart30(g2: number): number {
  const clamped = clamp(g2, 0, 20);
  return Number(((clamped / 20) * UNI_PART_MAX).toFixed(1));
}

export function g3ToUni100(g3: number): number {
  return Number(clamp(g3 * 5, 0, UNI_TOTAL_MAX).toFixed(1));
}

export function estimateFinal40(
  predTotal100: number,
  mid30: number,
  part30: number
): number {
  const coursework = clamp(mid30, 0, UNI_MID_MAX) + clamp(part30, 0, UNI_PART_MAX);
  return Number(clamp(predTotal100 - coursework, 0, UNI_FINAL_MAX).toFixed(1));
}

export function requiredFinalForPass(mid30: number, part30: number): number {
  const coursework = clamp(mid30, 0, UNI_MID_MAX) + clamp(part30, 0, UNI_PART_MAX);
  return Number(Math.max(0, UNI_PASS_MARK - coursework).toFixed(1));
}

export function getUniGradeLabel(score100: number): string {
  if (score100 >= 84) return "ممتاز (A)";
  if (score100 >= 76) return "جيد جداً (B)";
  if (score100 >= 68) return "جيد (C)";
  if (score100 >= UNI_PASS_MARK) return "مقبول (D)";
  return "راسب (F)";
}
