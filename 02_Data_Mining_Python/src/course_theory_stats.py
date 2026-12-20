"""Course Theory Implementation: Han, Kamber & Pei (3rd ed.) Chapters 1 & 2.

Implements:
1. Complete 33-attribute taxonomy (+ integrated subject) by Ch02 data type.
2. Descriptive statistics (Mean, 10% Trimmed Mean, Median, Mode, Midrange, Skewness,
   Five-Number Summary: Min, Q1, Median, Q3, Max, and IQR).
3. Outlier detection via Tukey's 1.5*IQR and 3.0*IQR extreme rules.
4. Mixed-Type Dissimilarity Matrix (Ch02 Slide 37) supporting Nominal, Symmetric Binary,
   Asymmetric Binary, Ordinal (rank-normalized), and Ratio-Scaled Numeric attributes.
5. Minkowski (L1, L2, L_inf) and Cosine distances, plus Top-K similar student lookup.
"""

from __future__ import annotations

import json
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats

from config import (
    ASYMMETRIC_BINARY_ATTRS,
    METRICS_DIR,
    NOMINAL_ATTRS,
    NUMERIC_RATIO_ATTRS,
    ORDINAL_ATTRS,
    PROCESSED_DATA_DIR,
    SYMMETRIC_BINARY_ATTRS,
)

ATTRIBUTE_METADATA: List[Dict[str, str]] = [
    {"attribute": "school", "ch02_type": "Nominal", "domain": "GP, MS", "description": "Student's school (Gabriel Pereira or Mousinho da Silveira)"},
    {"attribute": "sex", "ch02_type": "Symmetric Binary", "domain": "F, M", "description": "Student's sex (female or male)"},
    {"attribute": "age", "ch02_type": "Numeric (Ratio-Scaled)", "domain": "15 to 22", "description": "Student's age in years"},
    {"attribute": "address", "ch02_type": "Symmetric Binary", "domain": "U, R", "description": "Home address type (urban or rural)"},
    {"attribute": "famsize", "ch02_type": "Symmetric Binary", "domain": "LE3, GT3", "description": "Family size (<=3 or >3)"},
    {"attribute": "Pstatus", "ch02_type": "Symmetric Binary", "domain": "T, A", "description": "Parent's cohabitation status (together or apart)"},
    {"attribute": "Medu", "ch02_type": "Ordinal", "domain": "0..4", "description": "Mother's education (0: none to 4: higher education)"},
    {"attribute": "Fedu", "ch02_type": "Ordinal", "domain": "0..4", "description": "Father's education (0: none to 4: higher education)"},
    {"attribute": "Mjob", "ch02_type": "Nominal", "domain": "teacher, health, services, at_home, other", "description": "Mother's job"},
    {"attribute": "Fjob", "ch02_type": "Nominal", "domain": "teacher, health, services, at_home, other", "description": "Father's job"},
    {"attribute": "reason", "ch02_type": "Nominal", "domain": "home, reputation, course, other", "description": "Reason to choose this school"},
    {"attribute": "guardian", "ch02_type": "Nominal", "domain": "mother, father, other", "description": "Student's primary guardian"},
    {"attribute": "traveltime", "ch02_type": "Ordinal", "domain": "1..4", "description": "Home-to-school travel time (1: <15m to 4: >1h)"},
    {"attribute": "studytime", "ch02_type": "Ordinal", "domain": "1..4", "description": "Weekly study time (1: <2h to 4: >10h)"},
    {"attribute": "failures", "ch02_type": "Numeric (Ratio-Scaled)", "domain": "0..3 (4 means >=4)", "description": "Number of past class failures"},
    {"attribute": "schoolsup", "ch02_type": "Asymmetric Binary", "domain": "yes, no", "description": "Extra educational support from school"},
    {"attribute": "famsup", "ch02_type": "Asymmetric Binary", "domain": "yes, no", "description": "Family educational support"},
    {"attribute": "paid", "ch02_type": "Asymmetric Binary", "domain": "yes, no", "description": "Extra paid classes within the course subject"},
    {"attribute": "activities", "ch02_type": "Asymmetric Binary", "domain": "yes, no", "description": "Extra-curricular activities"},
    {"attribute": "nursery", "ch02_type": "Asymmetric Binary", "domain": "yes, no", "description": "Attended nursery school"},
    {"attribute": "higher", "ch02_type": "Asymmetric Binary", "domain": "yes, no", "description": "Wants to take higher education"},
    {"attribute": "internet", "ch02_type": "Asymmetric Binary", "domain": "yes, no", "description": "Internet access at home"},
    {"attribute": "romantic", "ch02_type": "Asymmetric Binary", "domain": "yes, no", "description": "In a romantic relationship"},
    {"attribute": "famrel", "ch02_type": "Ordinal", "domain": "1..5", "description": "Quality of family relationships (1: very bad to 5: excellent)"},
    {"attribute": "freetime", "ch02_type": "Ordinal", "domain": "1..5", "description": "Free time after school (1: very low to 5: very high)"},
    {"attribute": "goout", "ch02_type": "Ordinal", "domain": "1..5", "description": "Going out with friends (1: very low to 5: very high)"},
    {"attribute": "Dalc", "ch02_type": "Ordinal", "domain": "1..5", "description": "Workday alcohol consumption (1: very low to 5: very high)"},
    {"attribute": "Walc", "ch02_type": "Ordinal", "domain": "1..5", "description": "Weekend alcohol consumption (1: very low to 5: very high)"},
    {"attribute": "health", "ch02_type": "Ordinal", "domain": "1..5", "description": "Current health status (1: very bad to 5: very good)"},
    {"attribute": "absences", "ch02_type": "Numeric (Ratio-Scaled)", "domain": "0..93", "description": "Number of school absences"},
    {"attribute": "G1", "ch02_type": "Numeric (Ratio-Scaled)", "domain": "0..20", "description": "First period grade (Target/Midterm input)"},
    {"attribute": "G2", "ch02_type": "Numeric (Ratio-Scaled)", "domain": "0..20", "description": "Second period grade (Target/Midterm input)"},
    {"attribute": "G3", "ch02_type": "Numeric (Ratio-Scaled)", "domain": "0..20", "description": "Final grade (Primary prediction target)"},
    {"attribute": "subject", "ch02_type": "Nominal (Integrated)", "domain": "Math, Portuguese", "description": "Course subject added during multi-dataset integration"},
]


def build_attribute_taxonomy(save_outputs: bool = True) -> pd.DataFrame:
    """Return the Ch02 attribute taxonomy DataFrame (33 raw + integrated subject)."""
    df_tax = pd.DataFrame(ATTRIBUTE_METADATA)
    if save_outputs:
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
        df_tax.to_csv(PROCESSED_DATA_DIR / "attribute_taxonomy_33.csv", index=False)
    return df_tax


def compute_descriptive_statistics(
    df: pd.DataFrame,
    cols: Optional[List[str]] = None,
    save_outputs: bool = True,
) -> pd.DataFrame:
    """Compute central tendency, dispersion, skewness, and Five-Number Summary."""
    if cols is None:
        cols = [c for c in NUMERIC_RATIO_ATTRS + ORDINAL_ATTRS if c in df.columns]

    rows = []
    for col in cols:
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        q1 = float(s.quantile(0.25))
        median = float(s.median())
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        vmin = float(s.min())
        vmax = float(s.max())
        mode_vals = s.mode()
        mode_val = float(mode_vals.iloc[0]) if not mode_vals.empty else np.nan
        rows.append(
            {
                "attribute": col,
                "ch02_type": "Numeric" if col in NUMERIC_RATIO_ATTRS else "Ordinal",
                "count": int(len(s)),
                "mean": round(float(s.mean()), 4),
                "trimmed_mean_10pct": round(float(stats.trim_mean(s.to_numpy(), 0.1)), 4),
                "median": round(median, 4),
                "mode": round(mode_val, 4),
                "midrange": round((vmin + vmax) / 2.0, 4),
                "std": round(float(s.std(ddof=1)), 4),
                "variance": round(float(s.var(ddof=1)), 4),
                "skewness": round(float(s.skew()), 4),
                "min": round(vmin, 4),
                "Q1": round(q1, 4),
                "Q3": round(q3, 4),
                "max": round(vmax, 4),
                "IQR": round(iqr, 4),
            }
        )

    stats_df = pd.DataFrame(rows)
    if save_outputs:
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
        stats_df.to_csv(PROCESSED_DATA_DIR / "descriptive_stats_summary.csv", index=False)
    return stats_df


def detect_iqr_outliers(
    df: pd.DataFrame,
    cols: Optional[List[str]] = None,
    save_outputs: bool = True,
) -> Tuple[pd.DataFrame, Dict]:
    """Detect outliers using Tukey's 1.5*IQR (mild/standard) and 3.0*IQR (extreme) fences."""
    if cols is None:
        cols = [c for c in NUMERIC_RATIO_ATTRS + ORDINAL_ATTRS if c in df.columns]

    rows = []
    for col in cols:
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        q1 = float(s.quantile(0.25))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        lower_15 = q1 - 1.5 * iqr
        upper_15 = q3 + 1.5 * iqr
        lower_30 = q1 - 3.0 * iqr
        upper_30 = q3 + 3.0 * iqr

        mask_15 = (s < lower_15) | (s > upper_15)
        mask_30 = (s < lower_30) | (s > upper_30)
        n_15 = int(mask_15.sum())
        n_30 = int(mask_30.sum())

        rows.append(
            {
                "attribute": col,
                "Q1": round(q1, 4),
                "Q3": round(q3, 4),
                "IQR": round(iqr, 4),
                "lower_fence_1_5x": round(lower_15, 4),
                "upper_fence_1_5x": round(upper_15, 4),
                "outlier_count_1_5x": n_15,
                "outlier_pct_1_5x": round(n_15 / len(s) * 100.0, 2),
                "extreme_count_3_0x": n_30,
                "min_observed": round(float(s.min()), 4),
                "max_observed": round(float(s.max()), 4),
            }
        )

    out_df = pd.DataFrame(rows)
    summary = {
        "total_attributes_checked": int(len(out_df)),
        "attributes_with_outliers": out_df.loc[out_df["outlier_count_1_5x"] > 0, "attribute"].tolist(),
        "absences_outliers_1_5x": int(
            out_df.loc[out_df["attribute"] == "absences", "outlier_count_1_5x"].iloc[0]
        )
        if "absences" in out_df["attribute"].values
        else 0,
        "records": out_df.to_dict(orient="records"),
    }

    if save_outputs:
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        out_df.to_csv(PROCESSED_DATA_DIR / "outliers_iqr_report.csv", index=False)
        with open(METRICS_DIR / "outliers_iqr_summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
    return out_df, summary


def _default_mixed_feature_spec(columns: List[str]) -> Dict[str, str]:
    """Map column names present in df to their Han et al. Ch02 attribute types."""
    spec: Dict[str, str] = {}
    for c in columns:
        if c in ("G1", "G2", "G3", "student_group_id", "is_shared_student", "passed", "at_risk", "risk_tier"):
            continue
        if c in NUMERIC_RATIO_ATTRS:
            spec[c] = "numeric"
        elif c in ORDINAL_ATTRS:
            spec[c] = "ordinal"
        elif c in SYMMETRIC_BINARY_ATTRS:
            spec[c] = "symmetric_binary"
        elif c in ASYMMETRIC_BINARY_ATTRS:
            spec[c] = "asymmetric_binary"
        elif c in NOMINAL_ATTRS:
            spec[c] = "nominal"
    return spec


def compute_mixed_dissimilarity_matrix(
    df: pd.DataFrame,
    feature_spec: Optional[Dict[str, str]] = None,
    reference_df: Optional[pd.DataFrame] = None,
) -> np.ndarray:
    """Compute pairwise Mixed-Type Dissimilarity Matrix (Han et al. Ch02 Slide 37).

    d(i, j) = sum_f(delta_ij^(f) * d_ij^(f)) / sum_f(delta_ij^(f))

    - Numeric (ratio/interval): d_ij = |x_i - x_j| / (max_f - min_f), delta = 1.
    - Ordinal: z_i = (r_i - 1) / (M_f - 1), d_ij = |z_i - z_j|, delta = 1.
    - Nominal & Symmetric Binary: d_ij = 0 if x_i == x_j else 1, delta = 1.
    - Asymmetric Binary: positive='yes'/'1'/1/True; delta = 0 if both negative (0-0),
      else delta = 1 and d_ij = 0 if both positive (1-1) else 1.
    """
    if feature_spec is None:
        feature_spec = _default_mixed_feature_spec(list(df.columns))

    ref = reference_df if reference_df is not None else df
    n = len(df)
    num_sum = np.zeros((n, n), dtype=np.float64)
    den_sum = np.zeros((n, n), dtype=np.float64)

    for col, ftype in feature_spec.items():
        if col not in df.columns:
            continue
        vals = df[col]
        ref_vals = ref[col]

        if ftype == "numeric":
            arr = pd.to_numeric(vals, errors="coerce").to_numpy(dtype=np.float64)
            ref_arr = pd.to_numeric(ref_vals, errors="coerce").to_numpy(dtype=np.float64)
            vmin = np.nanmin(ref_arr)
            vmax = np.nanmax(ref_arr)
            span = vmax - vmin
            if span == 0 or np.isnan(span):
                continue
            valid = (~np.isnan(arr[:, None])) & (~np.isnan(arr[None, :]))
            diff = np.abs(arr[:, None] - arr[None, :]) / span
            diff = np.where(valid, diff, 0.0)
            delta = valid.astype(np.float64)

        elif ftype == "ordinal":
            arr = pd.to_numeric(vals, errors="coerce").to_numpy(dtype=np.float64)
            ref_arr = pd.to_numeric(ref_vals, errors="coerce").to_numpy(dtype=np.float64)
            levels = np.sort(np.unique(ref_arr[~np.isnan(ref_arr)]))
            m_f = len(levels)
            if m_f <= 1:
                continue
            # Map each value to rank index 0..(M_f - 1) and normalize by (M_f - 1)
            rank_map = {lvl: idx for idx, lvl in enumerate(levels)}
            z = np.array([rank_map.get(v, np.nan) / (m_f - 1.0) for v in arr], dtype=np.float64)
            valid = (~np.isnan(z[:, None])) & (~np.isnan(z[None, :]))
            diff = np.abs(z[:, None] - z[None, :])
            diff = np.where(valid, diff, 0.0)
            delta = valid.astype(np.float64)

        elif ftype in ("nominal", "symmetric_binary"):
            arr = vals.astype(str).to_numpy()
            missing = vals.isna().to_numpy()
            valid = (~missing[:, None]) & (~missing[None, :])
            diff = (arr[:, None] != arr[None, :]).astype(np.float64)
            diff = np.where(valid, diff, 0.0)
            delta = valid.astype(np.float64)

        elif ftype == "asymmetric_binary":
            pos = vals.astype(str).str.lower().isin({"yes", "1", "true"}).to_numpy()
            missing = vals.isna().to_numpy()
            valid = (~missing[:, None]) & (~missing[None, :])
            both_zero = (~pos[:, None]) & (~pos[None, :])
            delta = np.where(valid & (~both_zero), 1.0, 0.0)
            diff = (pos[:, None] != pos[None, :]).astype(np.float64)
            diff = np.where(delta > 0, diff, 0.0)

        else:
            raise ValueError(f"Unsupported Ch02 attribute type: {ftype}")

        num_sum += delta * diff
        den_sum += delta

    with np.errstate(divide="ignore", invalid="ignore"):
        mat = np.where(den_sum > 0, num_sum / den_sum, 0.0)
    np.fill_diagonal(mat, 0.0)
    return mat


def compute_mixed_dissimilarity_vector(
    query_row: pd.Series | Dict,
    reference_df: pd.DataFrame,
    feature_spec: Optional[Dict[str, str]] = None,
) -> np.ndarray:
    """Compute Ch02 Mixed-Type Dissimilarity from one query student to all reference rows."""
    if feature_spec is None:
        feature_spec = _default_mixed_feature_spec(list(reference_df.columns))

    q_series = pd.Series(query_row)
    m = len(reference_df)
    num_sum = np.zeros(m, dtype=np.float64)
    den_sum = np.zeros(m, dtype=np.float64)

    for col, ftype in feature_spec.items():
        if col not in reference_df.columns or col not in q_series.index:
            continue
        q_val = q_series[col]
        if pd.isna(q_val):
            continue
        ref_vals = reference_df[col]

        if ftype == "numeric":
            ref_arr = pd.to_numeric(ref_vals, errors="coerce").to_numpy(dtype=np.float64)
            qv = float(q_val)
            vmin, vmax = np.nanmin(ref_arr), np.nanmax(ref_arr)
            span = vmax - vmin
            if span == 0 or np.isnan(span):
                continue
            valid = ~np.isnan(ref_arr)
            diff = np.where(valid, np.abs(ref_arr - qv) / span, 0.0)
            delta = valid.astype(np.float64)

        elif ftype == "ordinal":
            ref_arr = pd.to_numeric(ref_vals, errors="coerce").to_numpy(dtype=np.float64)
            levels = np.sort(np.unique(ref_arr[~np.isnan(ref_arr)]))
            m_f = len(levels)
            if m_f <= 1:
                continue
            rank_map = {lvl: idx for idx, lvl in enumerate(levels)}
            qv = float(q_val)
            if qv not in rank_map:
                # Nearest rank fallback for custom user input
                qz = float(np.argmin(np.abs(levels - qv))) / (m_f - 1.0)
            else:
                qz = rank_map[qv] / (m_f - 1.0)
            rz = np.array([rank_map.get(v, np.nan) / (m_f - 1.0) for v in ref_arr], dtype=np.float64)
            valid = ~np.isnan(rz)
            diff = np.where(valid, np.abs(rz - qz), 0.0)
            delta = valid.astype(np.float64)

        elif ftype in ("nominal", "symmetric_binary"):
            q_str = str(q_val)
            valid = ~ref_vals.isna().to_numpy()
            diff = np.where(valid, (ref_vals.astype(str).to_numpy() != q_str).astype(np.float64), 0.0)
            delta = valid.astype(np.float64)

        elif ftype == "asymmetric_binary":
            q_pos = str(q_val).lower() in {"yes", "1", "true"}
            ref_pos = ref_vals.astype(str).str.lower().isin({"yes", "1", "true"}).to_numpy()
            valid = ~ref_vals.isna().to_numpy()
            both_zero = (~ref_pos) & (not q_pos)
            delta = np.where(valid & (~both_zero), 1.0, 0.0)
            diff = np.where(delta > 0, (ref_pos != q_pos).astype(np.float64), 0.0)

        else:
            continue

        num_sum += delta * diff
        den_sum += delta

    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den_sum > 0, num_sum / den_sum, 0.0)


def find_top_k_similar_students(
    query_row: pd.Series | Dict,
    reference_df: pd.DataFrame,
    k: int = 5,
    feature_spec: Optional[Dict[str, str]] = None,
) -> pd.DataFrame:
    """Return top-k nearest historical students using Ch02 Mixed-Type Dissimilarity."""
    dists = compute_mixed_dissimilarity_vector(query_row, reference_df, feature_spec=feature_spec)
    top_idx = np.argsort(dists)[:k]
    cols_to_show = [
        c
        for c in [
            "student_group_id", "subject", "school", "sex", "age",
            "studytime", "failures", "absences", "higher", "G1", "G2", "G3", "risk_tier",
        ]
        if c in reference_df.columns
    ]
    result = reference_df.iloc[top_idx][cols_to_show].copy()
    result.insert(0, "ch02_dissimilarity", np.round(dists[top_idx], 4))
    result.insert(1, "similarity_pct", np.round((1.0 - dists[top_idx]) * 100.0, 1))
    return result.reset_index(drop=True)


def compute_minkowski_and_cosine(
    df_sample: pd.DataFrame,
    numeric_cols: Optional[List[str]] = None,
) -> Dict[str, np.ndarray]:
    """Compute standardized L1, L2, L_inf Minkowski and Cosine distance matrices."""
    if numeric_cols is None:
        numeric_cols = ["age", "Medu", "Fedu", "traveltime", "studytime", "failures", "goout", "Dalc", "Walc", "absences"]

    X = df_sample[numeric_cols].to_numpy(dtype=np.float64)
    mean = X.mean(axis=0)
    std = np.where(X.std(axis=0) > 0, X.std(axis=0), 1.0)
    Z = (X - mean) / std

    diff = Z[:, None, :] - Z[None, :, :]
    l1 = np.sum(np.abs(diff), axis=2)
    l2 = np.sqrt(np.sum(diff ** 2, axis=2))
    linf = np.max(np.abs(diff), axis=2)

    norms = np.linalg.norm(Z, axis=1, keepdims=True)
    norms = np.where(norms > 0, norms, 1.0)
    cos_sim = (Z @ Z.T) / (norms @ norms.T)
    cos_dist = np.clip(1.0 - cos_sim, 0.0, 2.0)

    return {
        "L1_Manhattan": l1,
        "L2_Euclidean": l2,
        "Linf_Supremum": linf,
        "Cosine_Distance": cos_dist,
    }


def run_ch02_theory_analysis(df: pd.DataFrame, save_outputs: bool = True) -> Dict:
    """Run all Han et al. Ch02 statistical, outlier, and dissimilarity computations."""
    taxonomy_df = build_attribute_taxonomy(save_outputs=save_outputs)
    desc_df = compute_descriptive_statistics(df, save_outputs=save_outputs)
    outliers_df, outliers_summary = detect_iqr_outliers(df, save_outputs=save_outputs)

    # Select balanced representative 20-student cohort (10 Pass + 10 Fail) for matrix analysis
    sample_fail = df[df["at_risk"] == 1].head(10)
    sample_pass = df[df["at_risk"] == 0].head(10)
    sample_20 = pd.concat([sample_fail, sample_pass], ignore_index=True)

    mixed_mat = compute_mixed_dissimilarity_matrix(sample_20, reference_df=df)
    other_mats = compute_minkowski_and_cosine(sample_20)

    # Compare pairwise correlations between Ch02 Mixed Dissimilarity and Minkowski/Cosine
    triu_idx = np.triu_indices_from(mixed_mat, k=1)
    mixed_vec = mixed_mat[triu_idx]
    comparison_rows = []
    for name, mat in other_mats.items():
        vec = mat[triu_idx]
        corr = float(np.corrcoef(mixed_vec, vec)[0, 1])
        comparison_rows.append(
            {
                "metric": name,
                "mean_distance": round(float(vec.mean()), 4),
                "std_distance": round(float(vec.std()), 4),
                "min_distance": round(float(vec.min()), 4),
                "max_distance": round(float(vec.max()), 4),
                "pearson_corr_with_ch02_mixed": round(corr, 4),
            }
        )
    comparison_rows.insert(
        0,
        {
            "metric": "Ch02_Mixed_Type_Dissimilarity",
            "mean_distance": round(float(mixed_vec.mean()), 4),
            "std_distance": round(float(mixed_vec.std()), 4),
            "min_distance": round(float(mixed_vec.min()), 4),
            "max_distance": round(float(mixed_vec.max()), 4),
            "pearson_corr_with_ch02_mixed": 1.0,
        },
    )
    comp_df = pd.DataFrame(comparison_rows)

    # Average within-group vs between-group Ch02 dissimilarity (Pass vs Fail)
    fail_fail = mixed_mat[:10, :10][np.triu_indices(10, k=1)].mean()
    pass_pass = mixed_mat[10:, 10:][np.triu_indices(10, k=1)].mean()
    fail_pass = mixed_mat[:10, 10:].mean()

    analysis_summary = {
        "taxonomy_counts": taxonomy_df["ch02_type"].value_counts().to_dict(),
        "sample_20_mixed_dissimilarity_within_fail_mean": round(float(fail_fail), 4),
        "sample_20_mixed_dissimilarity_within_pass_mean": round(float(pass_pass), 4),
        "sample_20_mixed_dissimilarity_between_groups_mean": round(float(fail_pass), 4),
        "distance_metrics_comparison": comparison_rows,
        "mixed_matrix_20x20": np.round(mixed_mat, 4).tolist(),
        "sample_20_labels": [
            f"F{i+1}" if r == 1 else f"P{i-9}"
            for i, r in enumerate(sample_20["at_risk"].tolist())
        ],
    }

    if save_outputs:
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        comp_df.to_csv(PROCESSED_DATA_DIR / "dissimilarity_comparison.csv", index=False)
        pd.DataFrame(np.round(mixed_mat, 4), index=analysis_summary["sample_20_labels"], columns=analysis_summary["sample_20_labels"]).to_csv(
            PROCESSED_DATA_DIR / "mixed_dissimilarity_20x20.csv"
        )
        with open(METRICS_DIR / "dissimilarity_analysis.json", "w", encoding="utf-8") as f:
            json.dump(analysis_summary, f, indent=2)

    return {
        "taxonomy": taxonomy_df,
        "descriptive_stats": desc_df,
        "outliers": outliers_df,
        "outliers_summary": outliers_summary,
        "dissimilarity_comparison": comp_df,
        "dissimilarity_analysis": analysis_summary,
    }
