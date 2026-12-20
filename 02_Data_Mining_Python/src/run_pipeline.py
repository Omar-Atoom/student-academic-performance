"""End-to-end KDD pipeline orchestrator for the UCI Student Performance Project."""

from __future__ import annotations

# * ============================================================
# * Python Pipeline Orchestrator: مشغّل المراحل الست كاملة
# * Runs: 1) Load/Integrate  2) Ch02 IQR/Stats  3) 5-Model ML
# *       4) Ch03/Ch04 Theory  5) K-Means/Apriori  6) 14 Figures
# * ============================================================

import json
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ch03_ch04_theory import run_ch03_ch04_theory_analysis
from course_theory_stats import run_ch02_theory_analysis
from data_loader import integrate_datasets, load_raw_datasets
from descriptive_mining import run_association_rules, run_kmeans_personas
from eda_visualizations import generate_all_figures
from modeling import run_all_modeling


def run_full_pipeline() -> dict:
    """Execute all 8 KDD stages and save datasets, metrics, models, and 14 figures."""
    print("[1/6] Loading and integrating UCI Math + Portuguese datasets...")
    df_mat, df_por = load_raw_datasets()
    df_all, integration_info = integrate_datasets(df_mat, df_por, save_outputs=True)
    print(
        f"      Integrated {integration_info['integrated_rows']} rows "
        f"({integration_info['unique_student_entities']} unique student groups, "
        f"{integration_info['shared_student_pairs']} cross-subject pairs)."
    )

    print("[2/6] Running Han et al. Ch02 taxonomy, descriptive stats, 1.5xIQR outliers & dissimilarity...")
    ch02_results = run_ch02_theory_analysis(df_all, save_outputs=True)
    print(f"      Outliers in absences (1.5xIQR): {ch02_results['outliers_summary']['absences_outliers_1_5x']}")

    print("[3/6] Training & evaluating Dual-Scenario Classification & Regression models...")
    modeling_results = run_all_modeling(df_all, save_outputs=True)
    best_a_bin = modeling_results["scenario_a_early"]["best_binary_model"]
    best_b_bin = modeling_results["scenario_b_midterm"]["best_binary_model"]
    best_a_reg = modeling_results["scenario_a_early"]["best_regression_model"]
    best_b_reg = modeling_results["scenario_b_midterm"]["best_regression_model"]
    print(
        f"      Scenario A Best Binary: {best_a_bin['model']} "
        f"(ROC-AUC={best_a_bin['roc_auc']}, F1={best_a_bin['f1_at_risk']}) | "
        f"Reg: {best_a_reg['model']} (RMSE={best_a_reg['rmse']}, R2={best_a_reg['r2']})"
    )
    print(
        f"      Scenario B Best Binary: {best_b_bin['model']} "
        f"(ROC-AUC={best_b_bin['roc_auc']}, F1={best_b_bin['f1_at_risk']}) | "
        f"Reg: {best_b_reg['model']} (RMSE={best_b_reg['rmse']}, R2={best_b_reg['r2']})"
    )

    print("[4/6] Running Ch. 3 & Ch. 4 theory diagnostics (Chi2, Norm/Binning, ID3/C4.5/CART, Rules)...")
    ch03_ch04_results = run_ch03_ch04_theory_analysis(df_all, save_outputs=True)
    print(
        f"      Top Chi2: {ch03_ch04_results['top_chi_square_attribute']['attribute']} | "
        f"ID3/C4.5/CART Root: {ch03_ch04_results['id3_root_attribute']['attribute']} | "
        f"Rules: {ch03_ch04_results['n_tree_rules_extracted']}"
    )

    print("[5/6] Running K-Means student personas & Apriori association rules...")
    kmeans_results = run_kmeans_personas(df_all, save_outputs=True)
    rules_df = run_association_rules(df_all, save_outputs=True)
    print(f"      K-Means k={kmeans_results['chosen_k']} (Silhouette={kmeans_results['chosen_silhouette']}) | Rules mined={len(rules_df)}")

    print("[6/6] Generating 14 publication-quality 300-DPI figures...")
    figures = generate_all_figures(df_all, ch02_results, modeling_results, kmeans_results, rules_df)
    print(f"      Saved {len(figures)} figures to 02_Data_Mining_Python/outputs/figures/.")

    return {
        "integration_info": integration_info,
        "best_a_bin": best_a_bin,
        "best_b_bin": best_b_bin,
        "best_a_reg": best_a_reg,
        "best_b_reg": best_b_reg,
        "ch03_ch04_summary": ch03_ch04_results,
        "n_figures": len(figures),
        "n_rules": len(rules_df),
    }


if __name__ == "__main__":
    summary = run_full_pipeline()
    print("\nPipeline Summary:\n" + json.dumps(summary, indent=2))
