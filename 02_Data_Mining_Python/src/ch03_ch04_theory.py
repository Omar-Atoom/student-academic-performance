"""Course Ch. 3 (Data Preprocessing) & Ch. 4 / Book Ch. 8 (Classification) theory implementations."""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import joblib
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.tree import DecisionTreeClassifier, _tree

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import METRICS_DIR, MODELS_DIR, RANDOM_STATE
from data_loader import integrate_datasets, load_raw_datasets
from preprocessing import create_group_train_test_split, engineer_features


def chi_square_from_contingency(table: np.ndarray) -> Dict[str, float]:
    """Compute Pearson chi-square, degrees of freedom, and p-value (Ch. 3 Slides 16-18)."""
    arr = np.asarray(table, dtype=float)
    chi2_stat, p_value, dof, _ = chi2_contingency(arr, correction=False)
    n = float(arr.sum())
    min_dim = max(min(arr.shape) - 1, 1)
    cramers_v = float(np.sqrt(chi2_stat / (n * min_dim))) if n > 0 else 0.0
    return {
        "chi2_stat": round(float(chi2_stat), 4),
        "dof": int(dof),
        "p_value": float(p_value),
        "cramers_v": round(cramers_v, 4),
    }


def compute_chi_square_table(
    df: pd.DataFrame,
    target_col: str = "at_risk",
    attrs: Optional[Sequence[str]] = None,
    save_outputs: bool = True,
) -> pd.DataFrame:
    """Run Ch. 3 chi-square independence tests between nominal/binary features and outcome."""
    work = df.copy()
    if "has_prior_failures" not in work.columns and "failures" in work.columns:
        work["has_prior_failures"] = np.where(work["failures"] > 0, "yes", "no")

    candidate_attrs = list(
        attrs
        or [
            "has_prior_failures",
            "subject",
            "higher",
            "schoolsup",
            "school",
            "address",
            "romantic",
            "internet",
            "Mjob",
            "Fjob",
            "guardian",
        ]
    )

    rows: List[Dict[str, Any]] = []
    for attr in candidate_attrs:
        if attr not in work.columns:
            continue
        ct = pd.crosstab(work[attr], work[target_col])
        res = chi_square_from_contingency(ct.to_numpy())
        rows.append(
            {
                "attribute": attr,
                "categories": int(ct.shape[0]),
                "chi2_stat": res["chi2_stat"],
                "dof": res["dof"],
                "p_value": round(res["p_value"], 6),
                "cramers_v": res["cramers_v"],
                "significant_0_05": bool(res["p_value"] < 0.05),
                "significant_0_001": bool(res["p_value"] < 0.001),
            }
        )

    out_df = pd.DataFrame(rows).sort_values("chi2_stat", ascending=False).reset_index(drop=True)
    if save_outputs:
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        out_df.to_csv(METRICS_DIR / "ch03_chi_square_nominal.csv", index=False)
    return out_df


def compute_covariance_and_correlation(
    df: pd.DataFrame,
    pairs: Optional[Sequence[Tuple[str, str]]] = None,
    save_outputs: bool = True,
) -> pd.DataFrame:
    """Compute Cov(A,B) = E(A*B) - mean(A)*mean(B) and Pearson r (Ch. 3 Slides 19-22)."""
    selected_pairs = list(
        pairs
        or [
            ("G1", "G2"),
            ("G2", "G3"),
            ("G1", "G3"),
            ("failures", "G3"),
            ("absences", "G3"),
            ("studytime", "G3"),
            ("Medu", "G3"),
        ]
    )

    rows: List[Dict[str, Any]] = []
    for col_a, col_b in selected_pairs:
        if col_a not in df.columns or col_b not in df.columns:
            continue
        a = df[col_a].to_numpy(dtype=float)
        b = df[col_b].to_numpy(dtype=float)
        mean_a, mean_b = float(np.mean(a)), float(np.mean(b))
        std_a, std_b = float(np.std(a, ddof=0)), float(np.std(b, ddof=0))
        cov_ab = float(np.mean(a * b) - mean_a * mean_b)
        corr_r = cov_ab / (std_a * std_b) if (std_a > 0 and std_b > 0) else 0.0
        direction = "Positive" if cov_ab > 0 else ("Negative" if cov_ab < 0 else "Zero")
        rows.append(
            {
                "attr_a": col_a,
                "attr_b": col_b,
                "mean_a": round(mean_a, 4),
                "mean_b": round(mean_b, 4),
                "covariance": round(cov_ab, 4),
                "pearson_r": round(corr_r, 4),
                "direction": direction,
            }
        )

    out_df = pd.DataFrame(rows)
    if save_outputs:
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        out_df.to_csv(METRICS_DIR / "ch03_covariance_correlation.csv", index=False)
    return out_df


def min_max_normalize(
    vals: Sequence[float] | np.ndarray,
    new_min: float = 0.0,
    new_max: float = 1.0,
) -> np.ndarray:
    """Min-Max normalization mapping [min_A, max_A] -> [new_min, new_max] (Ch. 3 Slide 27)."""
    arr = np.asarray(vals, dtype=float)
    min_a, max_a = float(np.min(arr)), float(np.max(arr))
    if max_a == min_a:
        return np.full_like(arr, new_min, dtype=float)
    return ((arr - min_a) / (max_a - min_a)) * (new_max - new_min) + new_min


def z_score_normalize(vals: Sequence[float] | np.ndarray) -> np.ndarray:
    """Z-score normalization (v - mu) / sigma (Ch. 3 Slide 27)."""
    arr = np.asarray(vals, dtype=float)
    mu = float(np.mean(arr))
    sigma = float(np.std(arr, ddof=0))
    if sigma == 0.0:
        return np.zeros_like(arr, dtype=float)
    return (arr - mu) / sigma


def decimal_scaling_normalize(vals: Sequence[float] | np.ndarray) -> Tuple[np.ndarray, int]:
    """Decimal scaling v' = v / 10^j where max(|v'|) < 1 (Ch. 3 Slide 27)."""
    arr = np.asarray(vals, dtype=float)
    max_abs = float(np.max(np.abs(arr))) if len(arr) > 0 else 0.0
    j = 0
    if max_abs > 0:
        while max_abs / (10 ** j) >= 1.0:
            j += 1
    return arr / (10 ** j), j


def compute_normalization_and_binning(
    df: pd.DataFrame,
    save_outputs: bool = True,
) -> Dict[str, Any]:
    """Compare Min-Max, Z-Score, Decimal Scaling & Equal-Width/Equal-Freq Binning (Ch. 3 Slides 11, 27)."""
    norm_rows: List[Dict[str, Any]] = []
    for col in ["absences", "G3"]:
        arr = df[col].to_numpy(dtype=float)
        mm = min_max_normalize(arr)
        zs = z_score_normalize(arr)
        ds, j_exp = decimal_scaling_normalize(arr)
        norm_rows.append(
            {
                "attribute": col,
                "raw_min": float(np.min(arr)),
                "raw_max": float(np.max(arr)),
                "raw_mean": round(float(np.mean(arr)), 4),
                "raw_std": round(float(np.std(arr, ddof=0)), 4),
                "min_max_range": [round(float(mm.min()), 4), round(float(mm.max()), 4)],
                "z_score_range": [round(float(zs.min()), 4), round(float(zs.max()), 4)],
                "decimal_scaling_j": int(j_exp),
                "decimal_scaling_range": [round(float(ds.min()), 4), round(float(ds.max()), 4)],
            }
        )

    abs_s = df["absences"].astype(float)
    ew_bins = pd.cut(abs_s, bins=3, include_lowest=True)
    ew_summary = (
        pd.DataFrame({"bin": ew_bins.astype(str), "val": abs_s})
        .groupby("bin", observed=False)["val"]
        .agg(count="count", bin_mean="mean", bin_min="min", bin_max="max")
        .reset_index()
    )

    # Sort/rank before partitioning into 3 equal-frequency bins (handles ties at 0 cleanly)
    ef_bins = pd.qcut(abs_s.rank(method="first"), q=3, labels=["Bin 1 (Low)", "Bin 2 (Mid)", "Bin 3 (High)"])
    ef_summary = (
        pd.DataFrame({"bin": ef_bins.astype(str), "val": abs_s})
        .groupby("bin", observed=False)["val"]
        .agg(count="count", bin_mean="mean", bin_min="min", bin_max="max")
        .reset_index()
    )

    for summary_df in (ew_summary, ef_summary):
        summary_df["bin_mean"] = summary_df["bin_mean"].round(2)

    result = {
        "normalization_comparison": norm_rows,
        "absences_equal_width_bins": ew_summary.to_dict(orient="records"),
        "absences_equal_frequency_bins": ef_summary.to_dict(orient="records"),
    }
    if save_outputs:
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        with open(METRICS_DIR / "ch03_normalization_binning.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
    return result


def compute_entropy(y: Sequence[Any] | np.ndarray | pd.Series) -> float:
    """Compute Shannon entropy Info(D) = -sum(p_i * log2(p_i)) (Ch. 4 Slide 18)."""
    arr = np.asarray(y)
    n = len(arr)
    if n == 0:
        return 0.0
    _, counts = np.unique(arr, return_counts=True)
    probs = counts / float(n)
    probs = probs[probs > 0]
    return float(-np.sum(probs * np.log2(probs)))


def compute_information_gain(series: pd.Series, y: pd.Series | np.ndarray) -> Tuple[float, float, float]:
    """Compute Info(D), conditional entropy Info_A(D), and Gain(A) (Ch. 4 Slides 18-21)."""
    info_d = compute_entropy(y)
    n = float(len(y))
    y_arr = np.asarray(y)
    s_arr = np.asarray(series.astype(str))
    info_a = 0.0
    for val in np.unique(s_arr):
        mask = s_arr == val
        weight = float(np.sum(mask)) / n
        info_a += weight * compute_entropy(y_arr[mask])
    gain = info_d - info_a
    return info_d, info_a, gain


def compute_gain_ratio(series: pd.Series, y: pd.Series | np.ndarray) -> Tuple[float, float, float]:
    """Compute Gain(A), SplitInfo_A(D), and GainRatio(A) (Ch. 4 Slides 32-33)."""
    _, _, gain = compute_information_gain(series, y)
    s_arr = np.asarray(series.astype(str))
    split_info = compute_entropy(s_arr)
    gain_ratio = gain / split_info if split_info > 0 else 0.0
    return gain, split_info, gain_ratio


def compute_gini_impurity(y: Sequence[Any] | np.ndarray | pd.Series) -> float:
    """Compute Gini(D) = 1 - sum(p_i^2) (Ch. 4 Slide 34)."""
    arr = np.asarray(y)
    n = len(arr)
    if n == 0:
        return 0.0
    _, counts = np.unique(arr, return_counts=True)
    probs = counts / float(n)
    return float(1.0 - np.sum(probs ** 2))


def compute_best_binary_gini(
    series: pd.Series,
    y: pd.Series | np.ndarray,
) -> Tuple[float, float, float, str]:
    """Find minimum Gini_A(D) and maximum Delta Gini across binary partitions (Ch. 4 Slides 34-35)."""
    gini_d = compute_gini_impurity(y)
    s_arr = np.asarray(series.astype(str))
    y_arr = np.asarray(y)
    uniq = sorted(np.unique(s_arr).tolist())
    n = float(len(y_arr))
    if len(uniq) <= 1:
        return gini_d, gini_d, 0.0, "Single value"

    best_gini_a = float("inf")
    best_subset: Tuple[str, ...] = (uniq[0],)
    max_sub_size = len(uniq) // 2
    for size in range(1, max_sub_size + 1):
        for subset in itertools.combinations(uniq, size):
            mask = np.isin(s_arr, subset)
            n1 = float(np.sum(mask))
            n2 = n - n1
            if n1 == 0 or n2 == 0:
                continue
            gini_split = (n1 / n) * compute_gini_impurity(y_arr[mask]) + (n2 / n) * compute_gini_impurity(y_arr[~mask])
            if gini_split < best_gini_a:
                best_gini_a = gini_split
                best_subset = subset

    delta_gini = gini_d - best_gini_a
    split_desc = "{" + ", ".join(best_subset) + "}"
    return gini_d, best_gini_a, delta_gini, split_desc


def _prepare_discrete_scenario_a(df: pd.DataFrame) -> pd.DataFrame:
    """Create interpretable Scenario A categorical/binned columns (strictly no G1/G2)."""
    disc = pd.DataFrame(index=df.index)
    disc["has_prior_failures"] = np.where(df["failures"] > 0, "yes", "no")
    disc["failures_level"] = np.where(df["failures"] == 0, "0", np.where(df["failures"] == 1, "1", "2+"))
    disc["higher"] = df["higher"].astype(str)
    disc["subject"] = df["subject"].astype(str)
    disc["absences_bin"] = pd.cut(
        df["absences"],
        bins=[-1, 0, 5, 14, 1000],
        labels=["0", "1-5", "6-14", "15+"],
    ).astype(str)
    disc["studytime"] = df["studytime"].astype(str)
    disc["schoolsup"] = df["schoolsup"].astype(str)
    disc["school"] = df["school"].astype(str)
    disc["romantic"] = df["romantic"].astype(str)
    disc["Medu"] = df["Medu"].astype(str)
    return disc


def compute_attribute_selection_measures(
    df: pd.DataFrame,
    target_col: str = "at_risk",
    save_outputs: bool = True,
) -> pd.DataFrame:
    """Compare ID3 (Information Gain), C4.5 (Gain Ratio) & CART (Gini Index) on Scenario A features."""
    disc = _prepare_discrete_scenario_a(df)
    y = df[target_col]

    rows: List[Dict[str, Any]] = []
    for col in disc.columns:
        info_d, info_a, gain = compute_information_gain(disc[col], y)
        _, split_info, gain_ratio = compute_gain_ratio(disc[col], y)
        gini_d, gini_a, delta_gini, best_split = compute_best_binary_gini(disc[col], y)
        rows.append(
            {
                "attribute": col,
                "distinct_values": int(disc[col].nunique()),
                "info_D": round(info_d, 4),
                "info_A": round(info_a, 4),
                "gain_id3": round(gain, 4),
                "split_info": round(split_info, 4),
                "gain_ratio_c45": round(gain_ratio, 4),
                "gini_D": round(gini_d, 4),
                "gini_A_cart": round(gini_a, 4),
                "delta_gini_cart": round(delta_gini, 4),
                "cart_best_split": best_split,
            }
        )

    out_df = pd.DataFrame(rows)
    out_df["rank_id3"] = out_df["gain_id3"].rank(ascending=False, method="min").astype(int)
    out_df["rank_c45"] = out_df["gain_ratio_c45"].rank(ascending=False, method="min").astype(int)
    out_df["rank_cart"] = out_df["delta_gini_cart"].rank(ascending=False, method="min").astype(int)
    out_df = out_df.sort_values("gain_ratio_c45", ascending=False).reset_index(drop=True)

    if save_outputs:
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        out_df.to_csv(METRICS_DIR / "ch04_attribute_selection_measures.csv", index=False)
    return out_df


def assess_rule(mask: np.ndarray | pd.Series, y_true: np.ndarray | pd.Series, predicted_class: int) -> Dict[str, float]:
    """Compute rule Coverage(R) = n_covers / |D| and Accuracy(R) = n_correct / n_covers (Ch. 4 Slide 38)."""
    m = np.asarray(mask, dtype=bool)
    y_arr = np.asarray(y_true)
    total = len(y_arr)
    n_covers = int(np.sum(m))
    n_correct = int(np.sum(y_arr[m] == predicted_class)) if n_covers > 0 else 0
    coverage = float(n_covers / total) if total > 0 else 0.0
    accuracy = float(n_correct / n_covers) if n_covers > 0 else 0.0
    return {
        "n_covers": n_covers,
        "n_correct": n_correct,
        "coverage": round(coverage, 4),
        "accuracy": round(accuracy, 4),
    }


def _format_tree_condition(feature_name: str, threshold: float, go_left: bool) -> str:
    """Format interpretable decision-tree split conditions into human-readable clauses."""
    if feature_name in ("higher_yes", "subject_Math", "schoolsup_yes"):
        label = {
            "higher_yes": "higher_ed",
            "subject_Math": "subject=Math",
            "schoolsup_yes": "schoolsup",
        }[feature_name]
        if label == "subject=Math":
            return "subject!=Math" if go_left else "subject=Math"
        return f"{label}=no" if go_left else f"{label}=yes"
    op = "<=" if go_left else ">"
    if threshold == float(int(threshold)) or abs(threshold - round(threshold)) > 0.4:
        return f"{feature_name} {op} {threshold:.1f}"
    return f"{feature_name} {op} {threshold:.2f}"


def extract_and_assess_tree_rules(df: pd.DataFrame, save_outputs: bool = True) -> pd.DataFrame:
    """Extract IF-THEN rules from a leakage-free Entropy tree (max_depth=3) & assess Coverage/Accuracy."""
    feat_df = pd.DataFrame(
        {
            "failures": df["failures"].astype(float),
            "absences": df["absences"].astype(float),
            "higher_yes": (df["higher"].astype(str).str.lower() == "yes").astype(float),
            "subject_Math": (df["subject"].astype(str) == "Math").astype(float),
            "studytime": df["studytime"].astype(float),
            "schoolsup_yes": (df["schoolsup"].astype(str).str.lower() == "yes").astype(float),
            "Medu": df["Medu"].astype(float),
        },
        index=df.index,
    )
    feature_names = list(feat_df.columns)
    tr_idx, te_idx = create_group_train_test_split(df, test_size=0.20, random_state=RANDOM_STATE)

    # Use standard majority voting at leaves (Slide 14) so Rule Accuracy >= 0.50 is intuitive
    clf = DecisionTreeClassifier(
        criterion="entropy",
        max_depth=3,
        min_samples_leaf=25,
        random_state=RANDOM_STATE,
    )
    clf.fit(feat_df.iloc[tr_idx], df["at_risk"].iloc[tr_idx])

    tree = clf.tree_
    rules_rows: List[Dict[str, Any]] = []

    def recurse(node: int, clauses: List[str], conds: List[Tuple[str, float, bool]]) -> None:
        if tree.feature[node] != _tree.TREE_UNDEFINED:
            fname = feature_names[tree.feature[node]]
            thresh = float(tree.threshold[node])
            recurse(tree.children_left[node], clauses + [_format_tree_condition(fname, thresh, True)], conds + [(fname, thresh, True)])
            recurse(tree.children_right[node], clauses + [_format_tree_condition(fname, thresh, False)], conds + [(fname, thresh, False)])
            return

        counts = tree.value[node][0]
        pred_cls = int(np.argmax(counts))
        pred_label = "At-Risk (Fail)" if pred_cls == 1 else "Pass"

        mask_all = np.ones(len(feat_df), dtype=bool)
        for fname, thresh, go_left in conds:
            col_vals = feat_df[fname].to_numpy(dtype=float)
            mask_all &= (col_vals <= thresh) if go_left else (col_vals > thresh)

        test_mask = mask_all[te_idx]
        y_test = df["at_risk"].iloc[te_idx]
        stats_test = assess_rule(test_mask, y_test, pred_cls)
        stats_full = assess_rule(mask_all, df["at_risk"], pred_cls)

        rules_rows.append(
            {
                "rule_id": f"R{len(rules_rows) + 1}",
                "rule_if_then": f"IF {' AND '.join(clauses)} THEN {pred_label}",
                "predicted_outcome": pred_label,
                "test_covers": stats_test["n_covers"],
                "test_correct": stats_test["n_correct"],
                "test_coverage": stats_test["coverage"],
                "test_accuracy": stats_test["accuracy"],
                "full_covers": stats_full["n_covers"],
                "full_coverage": stats_full["coverage"],
                "full_accuracy": stats_full["accuracy"],
            }
        )

    recurse(0, [], [])
    out_df = pd.DataFrame(rules_rows).sort_values(["predicted_outcome", "full_accuracy"], ascending=[True, False]).reset_index(drop=True)
    if save_outputs:
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        out_df.to_csv(METRICS_DIR / "ch04_decision_tree_rules.csv", index=False)
    return out_df


def compute_extended_classification_diagnostics(
    df: pd.DataFrame,
    save_outputs: bool = True,
) -> pd.DataFrame:
    """Compute Ch. 4 Slides 45-47 diagnostics: Error Rate, Specificity (TNR), FPR, FNR, and Train vs Test gap."""
    tr_idx, te_idx = create_group_train_test_split(df, test_size=0.20, random_state=RANDOM_STATE)
    y_train = df["at_risk"].iloc[tr_idx].to_numpy()
    y_test = df["at_risk"].iloc[te_idx].to_numpy()

    specs = [
        ("Scenario A (Early Warning - No G1/G2)", False, MODELS_DIR / "scenario_a_binary_best.joblib"),
        ("Scenario B (Mid-Semester - With G1/G2)", True, MODELS_DIR / "scenario_b_binary_best.joblib"),
    ]

    rows: List[Dict[str, Any]] = []
    for scenario_name, include_midterm, model_path in specs:
        pipe = joblib.load(model_path)
        X_all = engineer_features(df, include_midterm_grades=include_midterm)
        y_pred_tr = pipe.predict(X_all.iloc[tr_idx])
        y_pred_te = pipe.predict(X_all.iloc[te_idx])

        tr_acc = float(accuracy_score(y_train, y_pred_tr))
        te_acc = float(accuracy_score(y_test, y_pred_te))
        tn, fp, fn, tp = confusion_matrix(y_test, y_pred_te, labels=[0, 1]).ravel()

        sens = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
        spec = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0
        prec = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
        fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
        fnr = float(fn / (fn + tp)) if (fn + tp) > 0 else 0.0

        est = pipe.named_steps.get("model")
        model_label = type(est).__name__
        rows.append(
            {
                "scenario": scenario_name,
                "best_model": model_label,
                "train_accuracy": round(tr_acc, 4),
                "test_accuracy": round(te_acc, 4),
                "train_test_gap": round(tr_acc - te_acc, 4),
                "test_error_rate": round(1.0 - te_acc, 4),
                "TP": int(tp),
                "FN": int(fn),
                "FP": int(fp),
                "TN": int(tn),
                "sensitivity_tpr": round(sens, 4),
                "specificity_tnr": round(spec, 4),
                "precision": round(prec, 4),
                "fpr": round(fpr, 4),
                "fnr": round(fnr, 4),
            }
        )

    out_df = pd.DataFrame(rows)
    if save_outputs:
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        out_df.to_csv(METRICS_DIR / "ch04_extended_evaluation.csv", index=False)
    return out_df


def run_ch03_ch04_theory_analysis(df: pd.DataFrame, save_outputs: bool = True) -> Dict[str, Any]:
    """Run all Ch. 3 & Ch. 4 analyses and persist a unified JSON summary."""
    chi_df = compute_chi_square_table(df, save_outputs=save_outputs)
    cov_df = compute_covariance_and_correlation(df, save_outputs=save_outputs)
    norm_bin = compute_normalization_and_binning(df, save_outputs=save_outputs)
    asm_df = compute_attribute_selection_measures(df, save_outputs=save_outputs)
    rules_df = extract_and_assess_tree_rules(df, save_outputs=save_outputs)
    ext_df = compute_extended_classification_diagnostics(df, save_outputs=save_outputs)

    summary = {
        "top_chi_square_attribute": chi_df.iloc[0].to_dict(),
        "id3_root_attribute": asm_df.sort_values("gain_id3", ascending=False).iloc[0].to_dict(),
        "c45_root_attribute": asm_df.sort_values("gain_ratio_c45", ascending=False).iloc[0].to_dict(),
        "cart_root_attribute": asm_df.sort_values("delta_gini_cart", ascending=False).iloc[0].to_dict(),
        "n_tree_rules_extracted": int(len(rules_df)),
        "extended_diagnostics": ext_df.to_dict(orient="records"),
        "covariance_pairs_count": int(len(cov_df)),
        "absences_decimal_scaling_j": norm_bin["normalization_comparison"][0]["decimal_scaling_j"],
    }
    if save_outputs:
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        with open(METRICS_DIR / "ch03_ch04_theory_summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
    return summary


if __name__ == "__main__":
    df_m, df_p = load_raw_datasets()
    df_all, _ = integrate_datasets(df_m, df_p, save_outputs=False)
    res = run_ch03_ch04_theory_analysis(df_all, save_outputs=True)
    print(json.dumps(res, indent=2))
