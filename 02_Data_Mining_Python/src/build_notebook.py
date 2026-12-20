"""Programmatically construct the 8-step KDD walkthrough Jupyter notebook."""

from __future__ import annotations

from pathlib import Path
import nbformat as nbf

from config import NOTEBOOKS_DIR

NOTEBOOK_PATH = NOTEBOOKS_DIR / "Student_Performance_KDD_Walkthrough.ipynb"


def build_notebook() -> Path:
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(nbf.v4.new_markdown_cell(
        "# Student Academic Performance Prediction — Complete 8-Step KDD Walkthrough\n\n"
        "**Course:** Data Mining (`10014412611`, Section `1`) | **Instructor:** Dr. Jawad Al-Rawashdeh  \n"
        "**Faculty:** Information Technology / Computer Science  \n"
        "**Dataset:** UCI Student Performance (`student-mat.csv` + `student-por.csv`)  \n"
        "**Textbook Alignment:** Han, Kamber & Pei — *Data Mining: Concepts and Techniques* (3rd ed.)\n\n"
        "### Team Members\n"
        "1. Omar Ibrahim Mohammad Atoom (`232414`)\n"
        "2. Ali Hasan Mohammad Atoom (`242038`)\n"
        "3. Zaid Abdelkarim Hussein Al-Harahsheh (`230165`)\n"
        "4. Obada Abdullah Yousef Al-Raoush (`230762`)\n"
        "5. Arafa Nimer Shaker Halawah (`221780`)\n"
        "6. Shurahbil Jamal Ahmad Alwan (`231770`)\n"
        "7. Kareem Fawzi Rasheed Zureiqat (`231583`)"
    ))

    cells.append(nbf.v4.new_code_cell(
        "import json, sys\n"
        "from pathlib import Path\n"
        "import numpy as np\n"
        "import pandas as pd\n"
        "import matplotlib.pyplot as plt\n"
        "from IPython.display import display, Image\n\n"
        "PROJECT_ROOT = Path('../..').resolve()\n"
        "SRC_DIR = PROJECT_ROOT / '02_Data_Mining_Python' / 'src'\n"
        "if str(SRC_DIR) not in sys.path:\n"
        "    sys.path.insert(0, str(SRC_DIR))\n\n"
        "from config import FIGURES_DIR, METRICS_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR\n"
        "from data_loader import load_raw_datasets, integrate_datasets\n"
        "from course_theory_stats import (\n"
        "    build_attribute_taxonomy, compute_descriptive_statistics,\n"
        "    detect_iqr_outliers, run_ch02_theory_analysis, find_top_k_similar_students\n"
        ")\n"
        "from preprocessing import create_group_train_test_split, engineer_features\n"
        "print('Environment configured. Project Root:', PROJECT_ROOT)"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## KDD Step 1 & 2: Data Selection & Multi-Dataset Integration (Leakage-Free)\n"
        "We load both `student-mat.csv` (395 rows) and `student-por.csv` (649 rows), tag `subject`, "
        "identify cross-subject shared students via the 13 UCI demographic/social key attributes, "
        "and build `student_group_id` for leakage-free Group-aware splitting."
    ))

    cells.append(nbf.v4.new_code_cell(
        "df_mat, df_por = load_raw_datasets(RAW_DATA_DIR)\n"
        "df_all, integ_summary = integrate_datasets(df_mat, df_por, save_outputs=False)\n"
        "print(json.dumps(integ_summary, indent=2))\n"
        "display(df_all[['subject', 'school', 'sex', 'age', 'studytime', 'failures', 'absences', 'G1', 'G2', 'G3', 'risk_tier', 'is_shared_student']].head(8))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## KDD Step 3: Han et al. Ch02 Attribute Taxonomy, Descriptive Statistics & 1.5×IQR Outliers"
    ))

    cells.append(nbf.v4.new_code_cell(
        "taxonomy_df = build_attribute_taxonomy(save_outputs=False)\n"
        "print('Ch02 Attribute Type Counts:')\n"
        "display(taxonomy_df['ch02_type'].value_counts().to_frame('count'))\n"
        "display(taxonomy_df.head(15))\n\n"
        "desc_df = compute_descriptive_statistics(df_all, save_outputs=False)\n"
        "display(desc_df)\n\n"
        "outliers_df, _ = detect_iqr_outliers(df_all, save_outputs=False)\n"
        "display(outliers_df[outliers_df['outlier_count_1_5x'] > 0])"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## KDD Step 4: Exploratory Data Analysis & Ch02 Graphic Displays\n"
        "We inspect Grade Histograms/KDE, Five-Number Summary Boxplots (`1.5×IQR`), Quantile & Q-Q Plots, and Correlations."
    ))

    cells.append(nbf.v4.new_code_cell(
        "for fname in ['01_grade_distributions_hist_kde.png', '02_five_number_boxplots_outliers.png', '03_quantile_and_qq_plots.png', '04_correlation_heatmap.png']:\n"
        "    display(Image(filename=str(FIGURES_DIR / fname)))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## KDD Step 5: Ch02 Slide 37 Mixed-Type Dissimilarity Matrix & Distance Comparison\n"
        "Formula:\n"
        "$$d(i, j) = \\frac{\\sum_{f=1}^{p} \\delta_{ij}^{(f)} d_{ij}^{(f)}}{\\sum_{f=1}^{p} \\delta_{ij}^{(f)}}$$"
    ))

    cells.append(nbf.v4.new_code_cell(
        "dissim_comp = pd.read_csv(PROCESSED_DATA_DIR / 'dissimilarity_comparison.csv')\n"
        "display(dissim_comp)\n"
        "display(Image(filename=str(FIGURES_DIR / '06_dissimilarity_heatmap_ch02.png')))\n\n"
        "print('Example Top-5 Similar Students to Student #0 using Ch02 Mixed-Type Dissimilarity:')\n"
        "display(find_top_k_similar_students(df_all.iloc[0], df_all.iloc[1:], k=5))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## KDD Step 6: Preprocessing, Feature Engineering & Group-Leakage Check"
    ))

    cells.append(nbf.v4.new_code_cell(
        "tr_idx, te_idx = create_group_train_test_split(df_all, test_size=0.20)\n"
        "tr_groups = set(df_all.iloc[tr_idx]['student_group_id'])\n"
        "te_groups = set(df_all.iloc[te_idx]['student_group_id'])\n"
        "print(f'Train rows: {len(tr_idx)} ({len(tr_groups)} groups) | Test rows: {len(te_idx)} ({len(te_groups)} groups) | Overlap: {len(tr_groups & te_groups)}')\n\n"
        "X_early = engineer_features(df_all, include_midterm_grades=False)\n"
        "X_mid = engineer_features(df_all, include_midterm_grades=True)\n"
        "print('Scenario A feature count:', X_early.shape[1], '| Contains G1/G2?', ('G1' in X_early.columns or 'G2' in X_early.columns))\n"
        "print('Scenario B feature count:', X_mid.shape[1], '| Contains G1/G2?', ('G1' in X_mid.columns and 'G2' in X_mid.columns))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## KDD Step 7: Predictive Modeling — Dual-Scenario Classification & Regression"
    ))

    cells.append(nbf.v4.new_code_cell(
        "bin_df = pd.read_csv(METRICS_DIR / 'binary_classification_metrics.csv')\n"
        "tier_df = pd.read_csv(METRICS_DIR / 'tier3_classification_metrics.csv')\n"
        "reg_df = pd.read_csv(METRICS_DIR / 'regression_metrics.csv')\n"
        "subj_df = pd.read_csv(METRICS_DIR / 'subject_comparison_metrics.csv')\n\n"
        "print('=== Binary Classification (At-Risk: G3 < 10) ===')\n"
        "display(bin_df)\n"
        "print('=== 3-Tier Risk Classification ===')\n"
        "display(tier_df)\n"
        "print('=== Regression (G3: 0-20) ===')\n"
        "display(reg_df)\n"
        "print('=== Subject-Specific Benchmark (Math vs Portuguese) ===')\n"
        "display(subj_df)\n\n"
        "for fname in ['07_classification_model_comparison.png', '08_roc_curves_dual_scenario.png', '09_confusion_matrices_best_models.png', '10_regression_comparison_and_residuals.png', '11_feature_importance_comparison.png']:\n"
        "    display(Image(filename=str(FIGURES_DIR / fname)))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## KDD Step 7b: Course Ch. 3 & Ch. 4 Theory Alignment\n"
        "Verifies **Chi-Square ($\\chi^2$)**, **Population Covariance**, **Min-Max / Z-Score / Decimal Scaling & Binning** (Ch. 3), "
        "plus **ID3 (Gain) vs C4.5 (Gain Ratio) vs CART (Gini Index)**, **IF-THEN Rule Coverage/Accuracy**, and **Specificity / Error Rate / Overfitting Gap** (Ch. 4)."
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('=== Ch. 3 Chi-Square Nominal Correlation Tests ===')\n"
        "display(pd.read_csv(METRICS_DIR / 'ch03_chi_square_nominal.csv'))\n"
        "print('=== Ch. 3 Population Covariance & Pearson r ===')\n"
        "display(pd.read_csv(METRICS_DIR / 'ch03_covariance_correlation.csv'))\n"
        "norm_bin = json.loads((METRICS_DIR / 'ch03_normalization_binning.json').read_text(encoding='utf-8'))\n"
        "print('=== Ch. 3 Normalization Comparison ===')\n"
        "display(pd.DataFrame(norm_bin['normalization_comparison']))\n\n"
        "print('=== Ch. 4 ID3 vs C4.5 vs CART Attribute Selection Measures (Scenario A) ===')\n"
        "display(pd.read_csv(METRICS_DIR / 'ch04_attribute_selection_measures.csv'))\n"
        "print('=== Ch. 4 Extracted Decision-Tree IF-THEN Rules (Coverage & Accuracy) ===')\n"
        "display(pd.read_csv(METRICS_DIR / 'ch04_decision_tree_rules.csv'))\n"
        "print('=== Ch. 4 Extended Evaluation (Train vs Test, Specificity, Error Rate) ===')\n"
        "display(pd.read_csv(METRICS_DIR / 'ch04_extended_evaluation.csv'))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## KDD Step 8: Descriptive Mining (K-Means Personas & Apriori Association Rules) & Conclusion"
    ))

    cells.append(nbf.v4.new_code_cell(
        "personas_df = pd.read_csv(METRICS_DIR / 'kmeans_personas.csv')\n"
        "rules_df = pd.read_csv(METRICS_DIR / 'association_rules.csv')\n"
        "print('=== K-Means Student Personas (k=4) ===')\n"
        "display(personas_df)\n"
        "print('=== Top-12 Apriori Association Rules ===')\n"
        "display(rules_df.head(12))\n\n"
        "display(Image(filename=str(FIGURES_DIR / '12_kmeans_elbow_silhouette_personas.png')))\n"
        "display(Image(filename=str(FIGURES_DIR / '13_association_rules_risk_lift.png')))"
    ))

    nb["cells"] = cells
    NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created notebook at {NOTEBOOK_PATH}")
    return NOTEBOOK_PATH


if __name__ == "__main__":
    build_notebook()
