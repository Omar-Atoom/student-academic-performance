"""Export real computed metrics, charts, sample batch, and trained model weights to web_bundle.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import Pipeline

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import COURSE_INFO, METRICS_DIR, PASS_THRESHOLD, PROCESSED_DATA_DIR, PROJECT_ROOT, RANDOM_STATE, TEAM_MEMBERS
from preprocessing import build_preprocessor, create_group_train_test_split, engineer_features

OUT_PATH = PROJECT_ROOT / "frontend" / "src" / "data" / "web_bundle.json"


def _export_scenario_models(df: pd.DataFrame, train_idx: np.ndarray, include_midterm: bool) -> Dict[str, Any]:
    X_all = engineer_features(df, include_midterm_grades=include_midterm)
    X_tr = X_all.iloc[train_idx]

    y_bin_tr = df["at_risk"].iloc[train_idx].to_numpy()
    y_tier_tr = df["risk_tier"].iloc[train_idx].to_numpy()
    y_reg_tr = df["G3"].iloc[train_idx].to_numpy(dtype=float)

    pre = build_preprocessor(X_tr)
    X_tr_mat = pre.fit_transform(X_tr)

    num_cols = list(pre.transformers_[0][2])
    cat_cols = list(pre.transformers_[1][2])

    scaler = pre.named_transformers_["num"].named_steps["scaler"]
    ohe = pre.named_transformers_["cat"].named_steps["onehot"]

    bin_clf = LogisticRegression(max_iter=1500, class_weight="balanced", random_state=RANDOM_STATE)
    bin_clf.fit(X_tr_mat, y_bin_tr)

    tier_clf = LogisticRegression(max_iter=1500, class_weight="balanced", random_state=RANDOM_STATE)
    tier_clf.fit(X_tr_mat, y_tier_tr)

    reg = Ridge(alpha=10.0)
    reg.fit(X_tr_mat, y_reg_tr)

    return {
        "include_midterm": include_midterm,
        "numeric_cols": num_cols,
        "num_means": [round(float(x), 6) for x in scaler.mean_],
        "num_scales": [round(float(x), 6) for x in scaler.scale_],
        "categorical_cols": cat_cols,
        "ohe_categories": [[str(v) for v in cats] for cats in ohe.categories_],
        "binary": {
            "coef": [round(float(x), 6) for x in bin_clf.coef_[0]],
            "intercept": round(float(bin_clf.intercept_[0]), 6),
        },
        "tier3": {
            "classes": [str(c) for c in tier_clf.classes_],
            "coef": [[round(float(x), 6) for x in row] for row in tier_clf.coef_],
            "intercept": [round(float(x), 6) for x in tier_clf.intercept_],
        },
        "regression": {
            "coef": [round(float(x), 6) for x in reg.coef_],
            "intercept": round(float(reg.intercept_), 6),
        },
    }


def main() -> None:
    df = pd.read_csv(PROCESSED_DATA_DIR / "students_integrated.csv")
    tax = pd.read_csv(PROCESSED_DATA_DIR / "attribute_taxonomy_33.csv")
    outliers = pd.read_csv(PROCESSED_DATA_DIR / "outliers_iqr_report.csv")
    bin_metrics = pd.read_csv(METRICS_DIR / "binary_classification_metrics.csv")
    reg_metrics = pd.read_csv(METRICS_DIR / "regression_metrics.csv")
    personas = pd.read_csv(METRICS_DIR / "kmeans_personas.csv")
    rules = pd.read_csv(METRICS_DIR / "association_rules.csv")

    with open(METRICS_DIR / "data_integration_summary.json", encoding="utf-8") as f:
        integ = json.load(f)
    with open(METRICS_DIR / "modeling_results.json", encoding="utf-8") as f:
        mod = json.load(f)

    train_idx, _ = create_group_train_test_split(df, test_size=0.20, random_state=RANDOM_STATE)

    # Overview charts
    grade_dist = []
    for g in range(0, 21):
        sub_g = df[df["G3"] == g]
        math_c = int((sub_g["subject"] == "Math").sum())
        por_c = int((sub_g["subject"] == "Portuguese").sum())
        grade_dist.append({"grade": g, "math": math_c, "portuguese": por_c, "total": math_c + por_c})

    fail_by_prior = []
    for f_count in sorted(df["failures"].unique()):
        sub_f = df[df["failures"] == f_count]
        fail_by_prior.append(
            {
                "failures": f"{int(f_count)} prior",
                "fail_rate_pct": round(float((sub_f["G3"] < PASS_THRESHOLD).mean() * 100), 1),
                "students": int(len(sub_f)),
            }
        )

    study_vs_g3 = []
    labels_map = {1: "<2h", 2: "2-5h", 3: "5-10h", 4: ">10h"}
    for st_val in [1, 2, 3, 4]:
        sub_s = df[df["studytime"] == st_val]
        yes_g3 = sub_s[sub_s["higher"] == "yes"]["G3"].mean()
        no_g3 = sub_s[sub_s["higher"] == "no"]["G3"].mean()
        study_vs_g3.append(
            {
                "studytime": labels_map[st_val],
                "wants_higher_yes": round(float(yes_g3), 2) if not np.isnan(yes_g3) else 0.0,
                "wants_higher_no": round(float(no_g3), 2) if not np.isnan(no_g3) else 0.0,
            }
        )

    bin_metrics["scenario_short"] = bin_metrics["scenario"].map(
        {
            "Scenario A (Early Warning - No G1/G2)": "Early",
            "Scenario B (Mid-Semester - With G1/G2)": "Midterm",
        }
    )
    reg_metrics["scenario_short"] = reg_metrics["scenario"].map(
        {
            "Scenario A (Early Warning - No G1/G2)": "Early",
            "Scenario B (Mid-Semester - With G1/G2)": "Midterm",
        }
    )
    out_nonzero = outliers[outliers["outlier_count_1_5x"] > 0][
        ["attribute", "Q1", "Q3", "IQR", "upper_fence_1_5x", "outlier_count_1_5x", "outlier_pct_1_5x"]
    ]
    personas_clean = personas[
        ["persona_label", "count", "pct_of_total", "mean_G3", "fail_rate_pct", "mean_failures", "mean_absences"]
    ].copy()
    personas_clean["short_name"] = personas_clean["persona_label"].apply(
        lambda s: s.split(": ", 1)[1] if ": " in s else s
    )

    sample_cols = [
        "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
        "Mjob", "Fjob", "reason", "guardian", "traveltime", "studytime", "failures",
        "schoolsup", "famsup", "paid", "activities", "nursery", "higher", "internet",
        "romantic", "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences",
        "G1", "G2", "subject",
    ]
    sample_batch = df.sample(25, random_state=RANDOM_STATE)[sample_cols].to_dict(orient="records")

    bundle = {
        "overview": {
            "course": COURSE_INFO,
            "team": TEAM_MEMBERS,
            "kpis": {
                "total_records": integ["integrated_rows"],
                "math_records": integ["math_rows"],
                "portuguese_records": integ["portuguese_rows"],
                "shared_student_pairs": integ["shared_student_pairs"],
                "pass_rate_pct": integ["pass_rate_pct"],
                "fail_at_risk_count": integ["fail_at_risk_count"],
                "early_best_auc": mod["scenario_a_early"]["best_binary_model"]["roc_auc"],
                "midterm_best_acc_pct": round(mod["scenario_b_midterm"]["best_binary_model"]["accuracy"] * 100, 1),
                "midterm_best_auc": mod["scenario_b_midterm"]["best_binary_model"]["roc_auc"],
                "midterm_best_r2": mod["scenario_b_midterm"]["best_regression_model"]["r2"],
            },
            "charts": {
                "grade_distribution": grade_dist,
                "failure_by_prior": fail_by_prior,
                "study_vs_g3": study_vs_g3,
            },
        },
        "insights": {
            "taxonomy": tax.to_dict(orient="records"),
            "outliers": out_nonzero.to_dict(orient="records"),
            "personas": personas_clean.to_dict(orient="records"),
            "rules": rules[["antecedent", "consequent", "support", "confidence", "lift"]].head(10).to_dict(orient="records"),
            "binary_models": bin_metrics[["scenario_short", "model", "accuracy", "f1_at_risk", "roc_auc"]].to_dict(orient="records"),
            "regression_models": reg_metrics[["scenario_short", "model", "mae", "rmse", "r2"]].to_dict(orient="records"),
            "feature_importance": {
                "early": mod["scenario_a_early"]["feature_importance_binary"][:10],
                "midterm": mod["scenario_b_midterm"]["feature_importance_binary"][:10],
            },
        },
        "models": {
            "early": _export_scenario_models(df, train_idx, include_midterm=False),
            "midterm": _export_scenario_models(df, train_idx, include_midterm=True),
        },
        "sample_batch": sample_batch,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(bundle, f, separators=(",", ":"))
    size_kb = OUT_PATH.stat().st_size / 1024.0
    print(f"Exported web bundle to {OUT_PATH} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
