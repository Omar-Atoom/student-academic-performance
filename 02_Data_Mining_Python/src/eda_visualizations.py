"""Generate 14 publication-quality 300-DPI figures for EDA, Ch02 theory, and model evaluation."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

from config import FIGURES_DIR, METRICS_DIR, PASS_THRESHOLD, THEME_COLORS


def _setup_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "legend.fontsize": 9,
            "figure.titlesize": 14,
            "figure.titleweight": "bold",
        }
    )


def generate_all_figures(
    df: pd.DataFrame,
    ch02_results: Dict[str, Any],
    modeling_results: Dict[str, Any],
    kmeans_results: Dict[str, Any],
    rules_df: pd.DataFrame,
    figures_dir: Path = FIGURES_DIR,
) -> List[Path]:
    """Create and save all 14 figures in 07_outputs/figures/."""
    _setup_style()
    figures_dir.mkdir(parents=True, exist_ok=True)
    saved: List[Path] = []

    # 1. Grade Distributions (Histogram + KDE for G1, G2, G3 & Math vs Portuguese)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for col, color in [("G1", THEME_COLORS["soft_blue"]), ("G2", THEME_COLORS["teal"]), ("G3", THEME_COLORS["navy"])]:
        sns.kdeplot(df[col], ax=axes[0], label=f"{col} (mean={df[col].mean():.2f})", lw=2.2, color=color, fill=True, alpha=0.12)
    axes[0].axvline(PASS_THRESHOLD, color=THEME_COLORS["crimson"], ls="--", lw=1.8, label=f"Pass Threshold (G3={PASS_THRESHOLD})")
    axes[0].set_title("Period Grade Distributions (G1, G2, G3)")
    axes[0].set_xlabel("Grade (0-20)")
    axes[0].set_ylabel("Density")
    axes[0].legend()

    sns.histplot(data=df, x="G3", hue="subject", bins=21, multiple="dodge", ax=axes[1],
                 palette={"Math": THEME_COLORS["navy"], "Portuguese": THEME_COLORS["teal"]}, alpha=0.85)
    axes[1].axvline(PASS_THRESHOLD, color=THEME_COLORS["crimson"], ls="--", lw=1.8, label="Pass Threshold (10)")
    axes[1].set_title("Final Grade (G3) Histogram by Subject (n=1,044)")
    axes[1].set_xlabel("Final Grade G3 (0-20)")
    axes[1].set_ylabel("Student Count")
    fig.suptitle("UCI Student Performance: Grade Distributions & Subject Comparison", y=1.02)
    plt.tight_layout()
    p1 = figures_dir / "01_grade_distributions_hist_kde.png"
    fig.savefig(p1, bbox_inches="tight")
    plt.close(fig)
    saved.append(p1)

    # 2. Five-Number Summary Boxplots & 1.5*IQR Outliers
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    sns.boxplot(data=df[["G1", "G2", "G3"]], ax=axes[0], palette=[THEME_COLORS["soft_blue"], THEME_COLORS["teal"], THEME_COLORS["navy"]])
    axes[0].axhline(PASS_THRESHOLD, color=THEME_COLORS["crimson"], ls="--", lw=1.2)
    axes[0].set_title("Five-Number Summary: Grades (G1, G2, G3)")
    axes[0].set_ylabel("Score (0-20)")

    sns.boxplot(data=df, x="subject", y="absences", ax=axes[1], palette={"Math": THEME_COLORS["navy"], "Portuguese": THEME_COLORS["teal"]})
    q1_a, q3_a = df["absences"].quantile([0.25, 0.75])
    fence_a = q3_a + 1.5 * (q3_a - q1_a)
    axes[1].axhline(fence_a, color=THEME_COLORS["crimson"], ls="--", lw=1.5, label=f"1.5×IQR Upper Fence ({fence_a:.1f})")
    axes[1].set_title("Absences Boxplot & 1.5×IQR Outlier Fence")
    axes[1].set_ylabel("Absences")
    axes[1].legend()

    sns.boxplot(data=df[["age", "failures", "studytime", "goout", "Dalc", "Walc"]], ax=axes[2], palette="Set2")
    axes[2].set_title("Behavioral & Prior-Failure Boxplots")
    axes[2].tick_params(axis="x", rotation=25)
    fig.suptitle("Han et al. Ch02: Five-Number Summary & Tukey 1.5×IQR Outlier Analysis", y=1.02)
    plt.tight_layout()
    p2 = figures_dir / "02_five_number_boxplots_outliers.png"
    fig.savefig(p2, bbox_inches="tight")
    plt.close(fig)
    saved.append(p2)

    # 3. Quantile Plot & Q-Q Plots (Ch02 Graphic Displays)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.8))
    g3_sorted = np.sort(df["G3"].to_numpy())
    f_vals = (np.arange(1, len(g3_sorted) + 1) - 0.5) / len(g3_sorted)
    axes[0].plot(f_vals, g3_sorted, color=THEME_COLORS["navy"], lw=2)
    axes[0].axhline(np.quantile(g3_sorted, 0.25), color=THEME_COLORS["amber"], ls=":", label=f"Q1 = {np.quantile(g3_sorted, 0.25):.1f}")
    axes[0].axhline(np.median(g3_sorted), color=THEME_COLORS["teal"], ls="--", label=f"Median = {np.median(g3_sorted):.1f}")
    axes[0].axhline(np.quantile(g3_sorted, 0.75), color=THEME_COLORS["crimson"], ls=":", label=f"Q3 = {np.quantile(g3_sorted, 0.75):.1f}")
    axes[0].set_title("Quantile Plot of Final Grade (G3)")
    axes[0].set_xlabel("f-value (Cumulative Proportion)")
    axes[0].set_ylabel("G3 Quantile")
    axes[0].legend()

    stats.probplot(df["G3"], dist="norm", plot=axes[1])
    axes[1].set_title("Normal Q-Q Plot: Final Grade (G3)")
    axes[1].get_lines()[0].set_color(THEME_COLORS["navy"])
    axes[1].get_lines()[1].set_color(THEME_COLORS["crimson"])

    stats.probplot(df["absences"], dist="norm", plot=axes[2])
    axes[2].set_title("Normal Q-Q Plot: Absences (Right-Skewed)")
    axes[2].get_lines()[0].set_color(THEME_COLORS["teal"])
    axes[2].get_lines()[1].set_color(THEME_COLORS["crimson"])

    fig.suptitle("Han et al. Ch02 Graphic Displays: Quantile & Normal Q-Q Plots", y=1.02)
    plt.tight_layout()
    p3 = figures_dir / "03_quantile_and_qq_plots.png"
    fig.savefig(p3, bbox_inches="tight")
    plt.close(fig)
    saved.append(p3)

    # 4. Correlation Heatmap
    corr_cols = ["age", "Medu", "Fedu", "traveltime", "studytime", "failures", "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences", "G1", "G2", "G3"]
    corr = df[corr_cols].corr()
    fig, ax = plt.subplots(figsize=(11, 9))
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r", center=0, square=True, linewidths=0.4, ax=ax, cbar_kws={"shrink": 0.8})
    ax.set_title("Pearson Correlation Matrix Across Numeric & Ordinal Attributes")
    plt.tight_layout()
    p4 = figures_dir / "04_correlation_heatmap.png"
    fig.savefig(p4, bbox_inches="tight")
    plt.close(fig)
    saved.append(p4)

    # 5. Scatter & Risk Factors
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    rng = np.random.default_rng(42)
    g2_j = df["G2"] + rng.uniform(-0.25, 0.25, len(df))
    g3_j = df["G3"] + rng.uniform(-0.25, 0.25, len(df))
    colors_risk = df["at_risk"].map({0: THEME_COLORS["teal"], 1: THEME_COLORS["crimson"]})
    axes[0].scatter(g2_j, g3_j, c=colors_risk, alpha=0.55, s=22, edgecolors="none")
    axes[0].axhline(PASS_THRESHOLD, color="black", ls="--", lw=1)
    axes[0].axvline(PASS_THRESHOLD, color="black", ls="--", lw=1)
    axes[0].set_title(f"G2 vs G3 Scatter (r = {df['G2'].corr(df['G3']):.3f})")
    axes[0].set_xlabel("Second Period Grade (G2)")
    axes[0].set_ylabel("Final Grade (G3)")

    fail_rates = df.groupby("failures")["at_risk"].mean() * 100
    sns.barplot(x=fail_rates.index, y=fail_rates.values, ax=axes[1], color=THEME_COLORS["crimson"])
    axes[1].set_title("At-Risk (Fail) Rate by Prior Failures")
    axes[1].set_xlabel("Number of Past Failures")
    axes[1].set_ylabel("Failure Rate (%)")
    for idx, val in enumerate(fail_rates.values):
        axes[1].text(idx, val + 1.5, f"{val:.1f}%", ha="center", fontweight="bold")

    sns.barplot(data=df, x="studytime", y="G3", hue="higher", ax=axes[2], palette={"yes": THEME_COLORS["navy"], "no": THEME_COLORS["amber"]})
    axes[2].set_title("Mean G3 by Study Time & Higher-Ed Aspiration")
    axes[2].set_xlabel("Weekly Study Time (1=<2h .. 4=>10h)")
    axes[2].set_ylabel("Mean Final Grade (G3)")

    fig.suptitle("Key Behavioral & Academic Drivers of Student Risk", y=1.02)
    plt.tight_layout()
    p5 = figures_dir / "05_scatter_and_risk_factors.png"
    fig.savefig(p5, bbox_inches="tight")
    plt.close(fig)
    saved.append(p5)

    # 6. Ch02 Mixed-Type Dissimilarity Matrix Heatmap (20-student cohort: 10 Fail + 10 Pass)
    da = ch02_results["dissimilarity_analysis"]
    mat_20 = np.array(da["mixed_matrix_20x20"])
    labels_20 = da["sample_20_labels"]
    fig, ax = plt.subplots(figsize=(9.5, 8))
    sns.heatmap(mat_20, xticklabels=labels_20, yticklabels=labels_20, cmap="YlGnBu", vmin=0, vmax=0.65, square=True, ax=ax,
                cbar_kws={"label": "Dissimilarity d(i, j)"})
    ax.axhline(10, color=THEME_COLORS["crimson"], lw=2)
    ax.axvline(10, color=THEME_COLORS["crimson"], lw=2)
    ax.set_title(
        f"Han et al. Ch02 Mixed-Type Dissimilarity Matrix (10 Fail [F1-F10] vs 10 Pass [P1-P10])\n"
        f"Within-Fail={da['sample_20_mixed_dissimilarity_within_fail_mean']:.3f}, "
        f"Within-Pass={da['sample_20_mixed_dissimilarity_within_pass_mean']:.3f}, "
        f"Between={da['sample_20_mixed_dissimilarity_between_groups_mean']:.3f}"
    )
    plt.tight_layout()
    p6 = figures_dir / "06_dissimilarity_heatmap_ch02.png"
    fig.savefig(p6, bbox_inches="tight")
    plt.close(fig)
    saved.append(p6)

    # 7. Binary Classification Model Comparison (Dual-Scenario)
    bin_df = pd.DataFrame(
        modeling_results["scenario_a_early"]["binary_classification"]
        + modeling_results["scenario_b_midterm"]["binary_classification"]
    )
    bin_df["Scenario"] = bin_df["scenario"].map(
        {
            "Scenario A (Early Warning - No G1/G2)": "Scenario A (Early Warning)",
            "Scenario B (Mid-Semester - With G1/G2)": "Scenario B (Mid-Semester)",
        }
    )
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
    sns.barplot(data=bin_df, x="model", y="roc_auc", hue="Scenario", ax=axes[0],
                palette={"Scenario A (Early Warning)": THEME_COLORS["amber"], "Scenario B (Mid-Semester)": THEME_COLORS["navy"]})
    axes[0].set_title("Test ROC-AUC Comparison (Binary At-Risk)")
    axes[0].set_ylim(0.5, 1.05)
    axes[0].tick_params(axis="x", rotation=20)
    axes[0].set_xlabel("")

    sns.barplot(data=bin_df, x="model", y="f1_at_risk", hue="Scenario", ax=axes[1],
                palette={"Scenario A (Early Warning)": THEME_COLORS["amber"], "Scenario B (Mid-Semester)": THEME_COLORS["teal"]})
    axes[1].set_title("Test F1-Score for At-Risk Students (G3 < 10)")
    axes[1].set_ylim(0.0, 1.05)
    axes[1].tick_params(axis="x", rotation=20)
    axes[1].set_xlabel("")

    fig.suptitle("Dual-Scenario Binary Classification Performance (5 Models)", y=1.02)
    plt.tight_layout()
    p7 = figures_dir / "07_classification_model_comparison.png"
    fig.savefig(p7, bbox_inches="tight")
    plt.close(fig)
    saved.append(p7)

    # 8. ROC Curves Dual-Scenario
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    for ax, sc_key, title in [
        (axes[0], "scenario_a", "Scenario A: Early Warning (No G1/G2)"),
        (axes[1], "scenario_b", "Scenario B: Mid-Semester (With G1/G2)"),
    ]:
        roc_dict = modeling_results["plot_payload"][sc_key]["roc_data"]
        for mname, rvals in roc_dict.items():
            ax.plot(rvals["fpr"], rvals["tpr"], lw=2, label=f"{mname} (AUC={rvals['auc']:.3f})")
        ax.plot([0, 1], [0, 1], "k--", lw=1, alpha=0.6)
        ax.set_title(title)
        ax.set_xlabel("False Positive Rate")
        ax.set_ylabel("True Positive Rate (At-Risk Recall)")
        ax.legend(loc="lower right", fontsize=8.5)
    fig.suptitle("ROC Curves Across All Classifiers (Group-Split Holdout Test Set)", y=1.02)
    plt.tight_layout()
    p8 = figures_dir / "08_roc_curves_dual_scenario.png"
    fig.savefig(p8, bbox_inches="tight")
    plt.close(fig)
    saved.append(p8)

    # 9. Confusion Matrices (Best Scenario A & Best Scenario B Binary + Tier3)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    cm_a = np.array(modeling_results["scenario_a_early"]["best_binary_model"]["confusion_matrix"])
    cm_b = np.array(modeling_results["scenario_b_midterm"]["best_binary_model"]["confusion_matrix"])
    cm_t = np.array(modeling_results["scenario_b_midterm"]["best_tier3_model"]["confusion_matrix"])

    sns.heatmap(cm_a, annot=True, fmt="d", cmap="Oranges", cbar=False, ax=axes[0],
                xticklabels=["Pass", "At-Risk"], yticklabels=["Pass", "At-Risk"])
    axes[0].set_title(f"Scenario A Binary\n({modeling_results['scenario_a_early']['best_binary_model']['model']})")
    axes[0].set_xlabel("Predicted")
    axes[0].set_ylabel("Actual")

    sns.heatmap(cm_b, annot=True, fmt="d", cmap="Blues", cbar=False, ax=axes[1],
                xticklabels=["Pass", "At-Risk"], yticklabels=["Pass", "At-Risk"])
    axes[1].set_title(f"Scenario B Binary\n({modeling_results['scenario_b_midterm']['best_binary_model']['model']})")
    axes[1].set_xlabel("Predicted")
    axes[1].set_ylabel("Actual")

    tiers = ["High Risk", "Medium Risk", "Low Risk"]
    sns.heatmap(cm_t, annot=True, fmt="d", cmap="Teal" if False else "Greens", cbar=False, ax=axes[2],
                xticklabels=tiers, yticklabels=tiers)
    axes[2].set_title(f"Scenario B 3-Tier Risk\n({modeling_results['scenario_b_midterm']['best_tier3_model']['model']})")
    axes[2].set_xlabel("Predicted")
    axes[2].set_ylabel("Actual")

    fig.suptitle("Confusion Matrices of Selected Best Models on Group-Holdout Test Set", y=1.03)
    plt.tight_layout()
    p9 = figures_dir / "09_confusion_matrices_best_models.png"
    fig.savefig(p9, bbox_inches="tight")
    plt.close(fig)
    saved.append(p9)

    # 10. Regression Comparison & Predicted vs Actual + Residuals
    reg_df = pd.DataFrame(
        modeling_results["scenario_a_early"]["regression"]
        + modeling_results["scenario_b_midterm"]["regression"]
    )
    reg_df["Scenario"] = reg_df["scenario"].map(
        {
            "Scenario A (Early Warning - No G1/G2)": "Scenario A (Early)",
            "Scenario B (Mid-Semester - With G1/G2)": "Scenario B (Mid-Sem)",
        }
    )
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    sns.barplot(data=reg_df, x="model", y="rmse", hue="Scenario", ax=axes[0],
                palette={"Scenario A (Early)": THEME_COLORS["amber"], "Scenario B (Mid-Sem)": THEME_COLORS["navy"]})
    axes[0].set_title("Regression RMSE Comparison (Lower is Better)")
    axes[0].tick_params(axis="x", rotation=22)
    axes[0].set_xlabel("")

    y_true_b = np.array(modeling_results["plot_payload"]["scenario_b"]["y_reg_test"])
    y_pred_b = np.array(modeling_results["plot_payload"]["scenario_b"]["best_reg_pred"])
    axes[1].scatter(y_true_b, y_pred_b, color=THEME_COLORS["navy"], alpha=0.6, s=25)
    axes[1].plot([0, 20], [0, 20], "r--", lw=1.6, label="Ideal y = x")
    axes[1].set_title(f"Scenario B Predicted vs Actual G3\n(R² = {modeling_results['scenario_b_midterm']['best_regression_model']['r2']:.3f})")
    axes[1].set_xlabel("Actual G3")
    axes[1].set_ylabel("Predicted G3")
    axes[1].legend()

    residuals = y_true_b - y_pred_b
    sns.histplot(residuals, bins=20, kde=True, ax=axes[2], color=THEME_COLORS["teal"])
    axes[2].axvline(0, color=THEME_COLORS["crimson"], ls="--", lw=1.5)
    axes[2].set_title("Scenario B Residual Distribution (Actual - Pred)")
    axes[2].set_xlabel("Residual Error (Grade Points)")

    fig.suptitle("G3 Grade Regression Evaluation & Residual Diagnostics", y=1.02)
    plt.tight_layout()
    p10 = figures_dir / "10_regression_comparison_and_residuals.png"
    fig.savefig(p10, bbox_inches="tight")
    plt.close(fig)
    saved.append(p10)

    # 11. Feature Importance Comparison (Scenario A vs Scenario B)
    fi_a = pd.DataFrame(modeling_results["scenario_a_early"]["feature_importance_binary"]).head(10).iloc[::-1]
    fi_b = pd.DataFrame(modeling_results["scenario_b_midterm"]["feature_importance_binary"]).head(10).iloc[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
    axes[0].barh(fi_a["feature"], fi_a["importance"], color=THEME_COLORS["amber"])
    axes[0].set_title("Top-10 Early-Warning Drivers (Scenario A - No G1/G2)")
    axes[0].set_xlabel("Normalized Importance")

    axes[1].barh(fi_b["feature"], fi_b["importance"], color=THEME_COLORS["navy"])
    axes[1].set_title("Top-10 Mid-Semester Drivers (Scenario B - With G1/G2)")
    axes[1].set_xlabel("Normalized Importance")

    fig.suptitle("Feature Importance Comparison: Early Warning vs Mid-Semester", y=1.02)
    plt.tight_layout()
    p11 = figures_dir / "11_feature_importance_comparison.png"
    fig.savefig(p11, bbox_inches="tight")
    plt.close(fig)
    saved.append(p11)

    # 12. K-Means Elbow, Silhouette & 2D PCA Student Personas
    sweep_df = pd.DataFrame(kmeans_results["k_sweep"])
    assign_df = pd.read_csv(METRICS_DIR / "kmeans_student_assignments.csv")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))

    ax_l = axes[0]
    ax_r = ax_l.twinx()
    l1 = ax_l.plot(sweep_df["k"], sweep_df["inertia"], "o-", color=THEME_COLORS["navy"], lw=2, label="Inertia (Elbow)")
    l2 = ax_r.plot(sweep_df["k"], sweep_df["silhouette"], "s--", color=THEME_COLORS["teal"], lw=2, label="Silhouette Score")
    ax_l.axvline(kmeans_results["chosen_k"], color=THEME_COLORS["crimson"], ls=":", lw=1.8)
    ax_l.set_title("K-Means Model Selection (Elbow & Silhouette)")
    ax_l.set_xlabel("Number of Clusters (k)")
    ax_l.set_ylabel("Inertia", color=THEME_COLORS["navy"])
    ax_r.set_ylabel("Silhouette Score", color=THEME_COLORS["teal"])
    lines = l1 + l2
    ax_l.legend(lines, [l.get_label() for l in lines], loc="center right")

    sns.scatterplot(
        data=assign_df, x="pca_x", y="pca_y", hue="persona_label",
        palette=[THEME_COLORS["teal"], THEME_COLORS["navy"], THEME_COLORS["amber"], THEME_COLORS["crimson"]],
        alpha=0.7, s=35, ax=axes[1],
    )
    axes[1].set_title("K-Means Student Personas in 2D PCA Space (k=4)")
    axes[1].set_xlabel("Principal Component 1")
    axes[1].set_ylabel("Principal Component 2")
    axes[1].legend(fontsize=8, loc="best")

    fig.suptitle("Unsupervised Student Segmentation (Han et al. Ch10 K-Means Clustering)", y=1.02)
    plt.tight_layout()
    p12 = figures_dir / "12_kmeans_elbow_silhouette_personas.png"
    fig.savefig(p12, bbox_inches="tight")
    plt.close(fig)
    saved.append(p12)

    # 13. Association Rules Risk Lift Chart
    fig, ax = plt.subplots(figsize=(11, 5.5))
    if not rules_df.empty:
        top_rules = rules_df.head(10).copy()
        top_rules["rule_label"] = top_rules["antecedent"] + "  =>  " + top_rules["consequent"]
        top_rules = top_rules.iloc[::-1]
        bar_colors = [
            THEME_COLORS["crimson"] if c == "Outcome=Fail" else THEME_COLORS["teal"]
            for c in top_rules["consequent"]
        ]
        bars = ax.barh(top_rules["rule_label"], top_rules["lift"], color=bar_colors)
        ax.axvline(1.0, color="black", ls="--", lw=1)
        for bar, conf, sup in zip(bars, top_rules["confidence"], top_rules["support"]):
            ax.text(
                bar.get_width() + 0.03,
                bar.get_y() + bar.get_height() / 2,
                f"Lift={bar.get_width():.2f} | Conf={conf*100:.0f}% | Sup={sup*100:.1f}%",
                va="center",
                fontsize=8.5,
            )
        ax.set_xlim(0, max(top_rules["lift"].max() * 1.45, 2.5))
    ax.set_title("Top-10 Apriori Association Rules by Lift (Red=Failure Risk, Teal=High Performer)")
    ax.set_xlabel("Lift")
    plt.tight_layout()
    p13 = figures_dir / "13_association_rules_risk_lift.png"
    fig.savefig(p13, bbox_inches="tight")
    plt.close(fig)
    saved.append(p13)

    # 14. Subject Comparison (Integrated vs Math vs Portuguese)
    sub_df = pd.DataFrame(modeling_results["subject_comparison"])
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.barplot(data=sub_df, x="dataset_scope", y="binary_roc_auc", hue="scenario", ax=axes[0],
                palette={"Scenario A (Early)": THEME_COLORS["amber"], "Scenario B (Mid-Sem)": THEME_COLORS["navy"]})
    axes[0].set_title("Random Forest ROC-AUC by Subject Scope")
    axes[0].set_ylim(0.5, 1.05)
    axes[0].set_xlabel("")

    sns.barplot(data=sub_df, x="dataset_scope", y="reg_rmse", hue="scenario", ax=axes[1],
                palette={"Scenario A (Early)": THEME_COLORS["amber"], "Scenario B (Mid-Sem)": THEME_COLORS["teal"]})
    axes[1].set_title("Random Forest Regression RMSE by Subject Scope")
    axes[1].set_xlabel("")

    fig.suptitle("Subject-Specific Generalization: Mathematics vs Portuguese (Cortez & Silva Benchmark)", y=1.02)
    plt.tight_layout()
    p14 = figures_dir / "14_subject_comparison_math_vs_por.png"
    fig.savefig(p14, bbox_inches="tight")
    plt.close(fig)
    saved.append(p14)

    return saved
