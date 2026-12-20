"""Dual-Scenario Classification & Regression Modeling with 5-Fold Group CV."""

from __future__ import annotations

# * ============================================================
# * Modeling: تدريب ومقارنة 5 نماذج تصنيف و5 نماذج انحدار
# * Evaluates Early Warning (no G1/G2) & Mid-Term (with G1/G2)
# * using 5-Fold Group CV (ROC-AUC, F1, Accuracy, MAE, RMSE, R2).
# * ============================================================

import json
from typing import Any, Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import (
    GradientBoostingClassifier,
    GradientBoostingRegressor,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    precision_score,
    recall_score,
    r2_score,
    roc_auc_score,
    roc_curve,
    root_mean_squared_error,
)
from sklearn.model_selection import GroupKFold, KFold, StratifiedKFold, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from config import METRICS_DIR, MODELS_DIR, PASS_THRESHOLD, RANDOM_STATE
from preprocessing import (
    build_preprocessor,
    create_group_train_test_split,
    engineer_features,
)


def _get_binary_classifiers() -> Dict[str, Any]:
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1500, class_weight="balanced", random_state=RANDOM_STATE
        ),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=6, min_samples_leaf=8, class_weight="balanced", random_state=RANDOM_STATE
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=300, max_depth=10, min_samples_leaf=3,
            class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=200, learning_rate=0.05, max_depth=4, random_state=RANDOM_STATE
        ),
        "MLP Neural Net": MLPClassifier(
            hidden_layer_sizes=(64, 32), max_iter=600, early_stopping=True,
            alpha=0.01, random_state=RANDOM_STATE
        ),
    }


def _get_multiclass_classifiers() -> Dict[str, Any]:
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1500, class_weight="balanced", random_state=RANDOM_STATE
        ),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=6, min_samples_leaf=8, class_weight="balanced", random_state=RANDOM_STATE
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=300, max_depth=10, min_samples_leaf=3,
            class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=200, learning_rate=0.05, max_depth=4, random_state=RANDOM_STATE
        ),
        "MLP Neural Net": MLPClassifier(
            hidden_layer_sizes=(64, 32), max_iter=600, early_stopping=True,
            alpha=0.01, random_state=RANDOM_STATE
        ),
    }


def _get_regressors() -> Dict[str, Any]:
    return {
        "Ridge Regression": Ridge(alpha=10.0),
        "Decision Tree": DecisionTreeRegressor(
            max_depth=6, min_samples_leaf=8, random_state=RANDOM_STATE
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=300, max_depth=10, min_samples_leaf=3,
            random_state=RANDOM_STATE, n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=200, learning_rate=0.05, max_depth=4, random_state=RANDOM_STATE
        ),
        "SVR (RBF)": SVR(kernel="rbf", C=5.0, epsilon=0.5),
    }


def _aggregate_feature_importance(
    pipeline: Pipeline,
    input_cols: List[str],
) -> List[Dict[str, Any]]:
    """Extract tree importances or linear coefficients aggregated to original features."""
    pre = pipeline.named_steps["preprocessor"]
    est = pipeline.named_steps["model"]
    feat_names = list(pre.get_feature_names_out())

    if hasattr(est, "feature_importances_"):
        raw_imp = np.asarray(est.feature_importances_, dtype=float)
    elif hasattr(est, "coef_"):
        coef = np.asarray(est.coef_, dtype=float)
        raw_imp = np.mean(np.abs(coef), axis=0) if coef.ndim > 1 else np.abs(coef)
    else:
        return []

    agg: Dict[str, float] = {c: 0.0 for c in input_cols}
    for fname, val in zip(feat_names, raw_imp):
        clean = fname.split("__", 1)[1] if "__" in fname else fname
        matched = clean
        if clean not in agg:
            # Find longest matching original column name prefix
            candidates = [c for c in input_cols if clean.startswith(c + "_")]
            if candidates:
                matched = max(candidates, key=len)
        agg[matched] = agg.get(matched, 0.0) + float(val)

    total = sum(agg.values()) or 1.0
    ranked = sorted(
        [
            {"feature": k, "importance": round(v / total, 5)}
            for k, v in agg.items()
        ],
        key=lambda x: x["importance"],
        reverse=True,
    )
    return ranked


def _evaluate_scenario(
    df: pd.DataFrame,
    scenario_key: str,
    include_midterm: bool,
    train_idx: np.ndarray,
    test_idx: np.ndarray,
) -> Tuple[Dict[str, Any], Dict[str, Pipeline], Dict[str, Any]]:
    """Train and evaluate Binary, 3-Tier, and Regression models for one scenario."""
    X_all = engineer_features(df, include_midterm_grades=include_midterm)
    groups = df["student_group_id"].to_numpy()

    X_train, X_test = X_all.iloc[train_idx], X_all.iloc[test_idx]
    y_bin_train = df["at_risk"].iloc[train_idx].to_numpy()
    y_bin_test = df["at_risk"].iloc[test_idx].to_numpy()
    y_tier_train = df["risk_tier"].iloc[train_idx].to_numpy()
    y_tier_test = df["risk_tier"].iloc[test_idx].to_numpy()
    y_reg_train = df["G3"].iloc[train_idx].to_numpy(dtype=float)
    y_reg_test = df["G3"].iloc[test_idx].to_numpy(dtype=float)

    gkf = GroupKFold(n_splits=5)

    # 1. Binary Classification (Positive class: at_risk == 1, i.e., G3 < 10)
    bin_rows = []
    bin_pipes: Dict[str, Pipeline] = {}
    roc_data: Dict[str, Dict[str, List[float]]] = {}

    for name, est in _get_binary_classifiers().items():
        pipe = Pipeline([("preprocessor", build_preprocessor(X_train)), ("model", est)])
        pipe.fit(X_train, y_bin_train)
        y_pred = pipe.predict(X_test)
        y_prob = pipe.predict_proba(X_test)[:, 1]

        # 5-fold GroupKFold CV on full dataset
        cv_aucs, cv_f1s = [], []
        for cv_tr, cv_va in gkf.split(X_all, df["at_risk"], groups=groups):
            cv_pipe = Pipeline([("preprocessor", build_preprocessor(X_all.iloc[cv_tr])), ("model", _get_binary_classifiers()[name])])
            cv_pipe.fit(X_all.iloc[cv_tr], df["at_risk"].iloc[cv_tr])
            cv_pred = cv_pipe.predict(X_all.iloc[cv_va])
            cv_prob = cv_pipe.predict_proba(X_all.iloc[cv_va])[:, 1]
            cv_aucs.append(roc_auc_score(df["at_risk"].iloc[cv_va], cv_prob))
            cv_f1s.append(f1_score(df["at_risk"].iloc[cv_va], cv_pred, zero_division=0))

        fpr, tpr, _ = roc_curve(y_bin_test, y_prob)
        roc_data[name] = {
            "fpr": [round(float(x), 4) for x in fpr],
            "tpr": [round(float(x), 4) for x in tpr],
            "auc": round(float(roc_auc_score(y_bin_test, y_prob)), 4),
        }

        cm = confusion_matrix(y_bin_test, y_pred, labels=[0, 1]).tolist()
        bin_rows.append(
            {
                "scenario": scenario_key,
                "model": name,
                "accuracy": round(float(accuracy_score(y_bin_test, y_pred)), 4),
                "balanced_accuracy": round(float(balanced_accuracy_score(y_bin_test, y_pred)), 4),
                "precision_at_risk": round(float(precision_score(y_bin_test, y_pred, zero_division=0)), 4),
                "recall_at_risk": round(float(recall_score(y_bin_test, y_pred, zero_division=0)), 4),
                "f1_at_risk": round(float(f1_score(y_bin_test, y_pred, zero_division=0)), 4),
                "macro_f1": round(float(f1_score(y_bin_test, y_pred, average="macro", zero_division=0)), 4),
                "roc_auc": round(float(roc_auc_score(y_bin_test, y_prob)), 4),
                "cv5_group_roc_auc_mean": round(float(np.mean(cv_aucs)), 4),
                "cv5_group_roc_auc_std": round(float(np.std(cv_aucs)), 4),
                "cv5_group_f1_mean": round(float(np.mean(cv_f1s)), 4),
                "confusion_matrix": cm,
            }
        )
        bin_pipes[name] = pipe

    # Select best binary classifier by 5-fold Group CV ROC-AUC (with Macro F1 tie-breaker)
    best_bin_row = max(bin_rows, key=lambda r: (r["cv5_group_roc_auc_mean"], r["macro_f1"]))
    best_bin_name = best_bin_row["model"]
    best_bin_pipe = bin_pipes[best_bin_name]

    # 2. 3-Tier Risk Classification (High Risk, Medium Risk, Low Risk)
    tier_labels = ["High Risk", "Medium Risk", "Low Risk"]
    tier_rows = []
    tier_pipes: Dict[str, Pipeline] = {}
    for name, est in _get_multiclass_classifiers().items():
        pipe = Pipeline([("preprocessor", build_preprocessor(X_train)), ("model", est)])
        pipe.fit(X_train, y_tier_train)
        y_pred = pipe.predict(X_test)
        cm = confusion_matrix(y_tier_test, y_pred, labels=tier_labels).tolist()
        tier_rows.append(
            {
                "scenario": scenario_key,
                "model": name,
                "accuracy": round(float(accuracy_score(y_tier_test, y_pred)), 4),
                "macro_f1": round(float(f1_score(y_tier_test, y_pred, average="macro", zero_division=0)), 4),
                "weighted_f1": round(float(f1_score(y_tier_test, y_pred, average="weighted", zero_division=0)), 4),
                "confusion_matrix": cm,
            }
        )
        tier_pipes[name] = pipe

    best_tier_row = max(tier_rows, key=lambda r: (r["macro_f1"], r["accuracy"]))
    best_tier_name = best_tier_row["model"]
    best_tier_pipe = tier_pipes[best_tier_name]

    # 3. Regression (G3: 0..20)
    reg_rows = []
    reg_pipes: Dict[str, Pipeline] = {}
    reg_predictions: Dict[str, List[float]] = {}
    for name, est in _get_regressors().items():
        pipe = Pipeline([("preprocessor", build_preprocessor(X_train)), ("model", est)])
        pipe.fit(X_train, y_reg_train)
        y_pred = np.clip(pipe.predict(X_test), 0.0, 20.0)

        cv_rmses, cv_r2s = [], []
        for cv_tr, cv_va in gkf.split(X_all, df["G3"], groups=groups):
            cv_pipe = Pipeline([("preprocessor", build_preprocessor(X_all.iloc[cv_tr])), ("model", _get_regressors()[name])])
            cv_pipe.fit(X_all.iloc[cv_tr], df["G3"].iloc[cv_tr])
            cv_pred = np.clip(cv_pipe.predict(X_all.iloc[cv_va]), 0.0, 20.0)
            cv_rmses.append(root_mean_squared_error(df["G3"].iloc[cv_va], cv_pred))
            cv_r2s.append(r2_score(df["G3"].iloc[cv_va], cv_pred))

        reg_rows.append(
            {
                "scenario": scenario_key,
                "model": name,
                "mae": round(float(mean_absolute_error(y_reg_test, y_pred)), 4),
                "rmse": round(float(root_mean_squared_error(y_reg_test, y_pred)), 4),
                "r2": round(float(r2_score(y_reg_test, y_pred)), 4),
                "cv5_group_rmse_mean": round(float(np.mean(cv_rmses)), 4),
                "cv5_group_rmse_std": round(float(np.std(cv_rmses)), 4),
                "cv5_group_r2_mean": round(float(np.mean(cv_r2s)), 4),
            }
        )
        reg_pipes[name] = pipe
        reg_predictions[name] = [round(float(v), 3) for v in y_pred]

    best_reg_row = min(reg_rows, key=lambda r: r["cv5_group_rmse_mean"])
    best_reg_name = best_reg_row["model"]
    best_reg_pipe = reg_pipes[best_reg_name]

    # Feature importance from Random Forest / Gradient Boosting (or best interpretable model)
    fi_pipe_bin = bin_pipes.get("Random Forest", best_bin_pipe)
    fi_pipe_reg = reg_pipes.get("Random Forest", best_reg_pipe)

    scenario_results = {
        "binary_classification": bin_rows,
        "best_binary_model": best_bin_row,
        "tier3_classification": tier_rows,
        "best_tier3_model": best_tier_row,
        "regression": reg_rows,
        "best_regression_model": best_reg_row,
        "feature_importance_binary": _aggregate_feature_importance(fi_pipe_bin, list(X_all.columns))[:15],
        "feature_importance_regression": _aggregate_feature_importance(fi_pipe_reg, list(X_all.columns))[:15],
        "feature_columns": list(X_all.columns),
    }

    best_models = {
        "binary": best_bin_pipe,
        "tier3": best_tier_pipe,
        "regression": best_reg_pipe,
    }

    plot_payload = {
        "roc_data": roc_data,
        "y_bin_test": y_bin_test.tolist(),
        "y_reg_test": y_reg_test.tolist(),
        "best_reg_pred": reg_predictions[best_reg_name],
        "best_binary_cm": best_bin_row["confusion_matrix"],
        "best_tier3_cm": best_tier_row["confusion_matrix"],
    }
    return scenario_results, best_models, plot_payload


def _evaluate_subject_subsets(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Evaluate Random Forest on Math-only and Portuguese-only for literature comparison."""
    rows = []
    for subj in ["Math", "Portuguese"]:
        sub_df = df[df["subject"] == subj].reset_index(drop=True)
        for scenario_name, inc_mid in [("Scenario A (Early)", False), ("Scenario B (Mid-Sem)", True)]:
            X = engineer_features(sub_df, include_midterm_grades=inc_mid)
            y_bin = sub_df["at_risk"].to_numpy()
            y_reg = sub_df["G3"].to_numpy(dtype=float)

            X_tr, X_te, yb_tr, yb_te, yr_tr, yr_te = train_test_split(
                X, y_bin, y_reg, test_size=0.20, stratify=y_bin, random_state=RANDOM_STATE
            )
            clf = Pipeline([
                ("preprocessor", build_preprocessor(X_tr)),
                ("model", RandomForestClassifier(n_estimators=300, max_depth=10, class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1)),
            ])
            clf.fit(X_tr, yb_tr)
            yb_pred = clf.predict(X_te)
            yb_prob = clf.predict_proba(X_te)[:, 1]

            reg = Pipeline([
                ("preprocessor", build_preprocessor(X_tr)),
                ("model", RandomForestRegressor(n_estimators=300, max_depth=10, random_state=RANDOM_STATE, n_jobs=-1)),
            ])
            reg.fit(X_tr, yr_tr)
            yr_pred = np.clip(reg.predict(X_te), 0.0, 20.0)

            rows.append(
                {
                    "dataset_scope": f"{subj} (n={len(sub_df)})",
                    "scenario": scenario_name,
                    "binary_accuracy": round(float(accuracy_score(yb_te, yb_pred)), 4),
                    "binary_f1_at_risk": round(float(f1_score(yb_te, yb_pred, zero_division=0)), 4),
                    "binary_roc_auc": round(float(roc_auc_score(yb_te, yb_prob)), 4),
                    "reg_rmse": round(float(root_mean_squared_error(yr_te, yr_pred)), 4),
                    "reg_mae": round(float(mean_absolute_error(yr_te, yr_pred)), 4),
                    "reg_r2": round(float(r2_score(yr_te, yr_pred)), 4),
                }
            )
    return rows


def run_all_modeling(df: pd.DataFrame, save_outputs: bool = True) -> Dict[str, Any]:
    """Run complete Dual-Scenario & Subject-Specific modeling suite and save models/metrics."""
    train_idx, test_idx = create_group_train_test_split(df, test_size=0.20, random_state=RANDOM_STATE)

    res_a, models_a, plot_a = _evaluate_scenario(
        df, "Scenario A (Early Warning - No G1/G2)", False, train_idx, test_idx
    )
    res_b, models_b, plot_b = _evaluate_scenario(
        df, "Scenario B (Mid-Semester - With G1/G2)", True, train_idx, test_idx
    )
    subject_rows = _evaluate_subject_subsets(df)

    master = {
        "split_info": {
            "total_records": int(len(df)),
            "train_records": int(len(train_idx)),
            "test_records": int(len(test_idx)),
            "train_unique_groups": int(df.iloc[train_idx]["student_group_id"].nunique()),
            "test_unique_groups": int(df.iloc[test_idx]["student_group_id"].nunique()),
            "group_overlap": 0,
            "pass_threshold_g3": PASS_THRESHOLD,
        },
        "scenario_a_early": res_a,
        "scenario_b_midterm": res_b,
        "subject_comparison": subject_rows,
        "plot_payload": {
            "scenario_a": plot_a,
            "scenario_b": plot_b,
        },
    }

    if save_outputs:
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        METRICS_DIR.mkdir(parents=True, exist_ok=True)

        joblib.dump(models_a["binary"], MODELS_DIR / "scenario_a_binary_best.joblib")
        joblib.dump(models_a["tier3"], MODELS_DIR / "scenario_a_tier3_best.joblib")
        joblib.dump(models_a["regression"], MODELS_DIR / "scenario_a_regressor_best.joblib")

        joblib.dump(models_b["binary"], MODELS_DIR / "scenario_b_binary_best.joblib")
        joblib.dump(models_b["tier3"], MODELS_DIR / "scenario_b_tier3_best.joblib")
        joblib.dump(models_b["regression"], MODELS_DIR / "scenario_b_regressor_best.joblib")

        # Export flat CSV tables for easy inspection, reports, and Streamlit
        pd.DataFrame(res_a["binary_classification"] + res_b["binary_classification"]).drop(columns=["confusion_matrix"]).to_csv(
            METRICS_DIR / "binary_classification_metrics.csv", index=False
        )
        pd.DataFrame(res_a["tier3_classification"] + res_b["tier3_classification"]).drop(columns=["confusion_matrix"]).to_csv(
            METRICS_DIR / "tier3_classification_metrics.csv", index=False
        )
        pd.DataFrame(res_a["regression"] + res_b["regression"]).to_csv(
            METRICS_DIR / "regression_metrics.csv", index=False
        )
        pd.DataFrame(subject_rows).to_csv(
            METRICS_DIR / "subject_comparison_metrics.csv", index=False
        )
        with open(METRICS_DIR / "modeling_results.json", "w", encoding="utf-8") as f:
            json.dump(master, f, indent=2)

    return master
