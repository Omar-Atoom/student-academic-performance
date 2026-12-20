"""Generate Progress_Report_Week8.docx and Final_Report_Student_Performance.docx."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

from config import (
    COURSE_INFO,
    FIGURES_DIR,
    FINAL_REPORT_DIR,
    METRICS_DIR,
    PROCESSED_DATA_DIR,
    PROGRESS_REPORT_DIR,
    TEAM_MEMBERS,
)

NAVY_HEX = "1B365D"
TEAL_HEX = "0D9488"
ALT_ROW_HEX = "F1F5F9"


def _set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _configure_base_doc() -> Document:
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.9)
        sec.right_margin = Inches(0.9)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.2
    normal.paragraph_format.space_after = Pt(5)
    return doc


def _add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = tbl.rows[0].cells
    for idx, text in enumerate(headers):
        _set_cell_bg(hdr_cells[idx], NAVY_HEX)
        _set_cell_margins(hdr_cells[idx])
        p = hdr_cells[idx].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(str(text))
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(255, 255, 255)
        if col_widths and idx < len(col_widths):
            hdr_cells[idx].width = Inches(col_widths[idx])

    for r_idx, row_vals in enumerate(rows):
        cells = tbl.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row_vals):
            if r_idx % 2 == 1:
                _set_cell_bg(cells[c_idx], ALT_ROW_HEX)
            _set_cell_margins(cells[c_idx], top=60, bottom=60, left=90, right=90)
            p = cells[c_idx].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(str(val))
            run.font.size = Pt(9.0)
            if col_widths and c_idx < len(col_widths):
                cells[c_idx].width = Inches(col_widths[c_idx])
    doc.add_paragraph()


def _add_heading_bar(doc: Document, title: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(15 if level == 1 else 12.5)
    run.font.color.rgb = RGBColor.from_string(NAVY_HEX if level == 1 else TEAL_HEX)
    if level == 1:
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="3" w:color="{TEAL_HEX}"/></w:pBdr>')
        p._p.get_or_add_pPr().append(pBdr)


def _add_figure(doc: Document, fig_name: str, caption: str, width_in: float = 6.2) -> None:
    fig_path = FIGURES_DIR / fig_name
    if not fig_path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(fig_path), width=Inches(width_in))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(71, 85, 105)


def _add_bilingual_cover(doc: Document, subtitle_en: str, subtitle_ar: str, milestone_label: str) -> None:
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r0 = p_top.add_run(f"{COURSE_INFO['faculty_en']}\n{COURSE_INFO['faculty_ar']}\n")
    r0.bold = True
    r0.font.size = Pt(12)
    r0.font.color.rgb = RGBColor.from_string(NAVY_HEX)

    p_course = doc.add_paragraph()
    p_course.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_c = p_course.add_run(
        f"Course: {COURSE_INFO['course_name_en']} ({COURSE_INFO['course_code']}) — Section {COURSE_INFO['section']}\n"
        f"المساق: {COURSE_INFO['course_name_ar']} | {COURSE_INFO['schedule_ar']}\n"
        f"Instructor: {COURSE_INFO['instructor_en']} ({COURSE_INFO['instructor_ar']})"
    )
    r_c.font.size = Pt(11)
    r_c.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph()
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = p_title.add_run(f"{COURSE_INFO['project_title_en']}\n")
    rt.bold = True
    rt.font.size = Pt(20)
    rt.font.color.rgb = RGBColor.from_string(NAVY_HEX)

    rt_ar = p_title.add_run(f"{COURSE_INFO['project_title_ar']}\n\n")
    rt_ar.bold = True
    rt_ar.font.size = Pt(15)
    rt_ar.font.color.rgb = RGBColor.from_string(TEAL_HEX)

    r_sub = p_title.add_run(f"{subtitle_en}\n{subtitle_ar}\n[{milestone_label}]")
    r_sub.bold = True
    r_sub.font.size = Pt(12.5)
    r_sub.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph()
    team_rows = [
        [str(m["idx"]), m["name_en"], m["name_ar"], m["student_id"], m["role_en"]]
        for m in TEAM_MEMBERS
    ]
    _add_styled_table(
        doc,
        ["#", "Student Name (EN)", "اسم الطالب (AR)", "University ID", "Assigned Responsibility"],
        team_rows,
        col_widths=[0.35, 1.85, 1.75, 0.85, 1.9],
    )
    doc.add_page_break()


def _load_metrics_bundle() -> dict:
    with open(METRICS_DIR / "data_integration_summary.json", encoding="utf-8") as f:
        integ = json.load(f)
    with open(METRICS_DIR / "modeling_results.json", encoding="utf-8") as f:
        mod = json.load(f)
    with open(METRICS_DIR / "outliers_iqr_summary.json", encoding="utf-8") as f:
        out_sum = json.load(f)
    with open(METRICS_DIR / "dissimilarity_analysis.json", encoding="utf-8") as f:
        dissim = json.load(f)
    with open(METRICS_DIR / "kmeans_personas.json", encoding="utf-8") as f:
        kmeans = json.load(f)
    with open(METRICS_DIR / "ch03_normalization_binning.json", encoding="utf-8") as f:
        norm_bin = json.load(f)

    return {
        "integ": integ,
        "mod": mod,
        "out_sum": out_sum,
        "dissim": dissim,
        "kmeans": kmeans,
        "norm_bin": norm_bin,
        "tax": pd.read_csv(PROCESSED_DATA_DIR / "attribute_taxonomy_33.csv"),
        "desc": pd.read_csv(PROCESSED_DATA_DIR / "descriptive_stats_summary.csv"),
        "outliers": pd.read_csv(PROCESSED_DATA_DIR / "outliers_iqr_report.csv"),
        "dissim_comp": pd.read_csv(PROCESSED_DATA_DIR / "dissimilarity_comparison.csv"),
        "bin_df": pd.read_csv(METRICS_DIR / "binary_classification_metrics.csv"),
        "tier_df": pd.read_csv(METRICS_DIR / "tier3_classification_metrics.csv"),
        "reg_df": pd.read_csv(METRICS_DIR / "regression_metrics.csv"),
        "subj_df": pd.read_csv(METRICS_DIR / "subject_comparison_metrics.csv"),
        "rules_df": pd.read_csv(METRICS_DIR / "association_rules.csv"),
        "chi_df": pd.read_csv(METRICS_DIR / "ch03_chi_square_nominal.csv"),
        "cov_df": pd.read_csv(METRICS_DIR / "ch03_covariance_correlation.csv"),
        "asm_df": pd.read_csv(METRICS_DIR / "ch04_attribute_selection_measures.csv"),
        "tree_rules_df": pd.read_csv(METRICS_DIR / "ch04_decision_tree_rules.csv"),
        "ext_eval_df": pd.read_csv(METRICS_DIR / "ch04_extended_evaluation.csv"),
    }


def generate_progress_report(bundle: dict) -> Path:
    """Create Week 8 Progress Report (.docx)."""
    doc = _configure_base_doc()
    _add_bilingual_cover(
        doc,
        "Milestone 2: Progress Report & Working Prototype Summary",
        "التقرير المرحلي (الأسبوع الثامن) — متابعة التنفيذ والنسخة الأولية",
        "Week 8 Deliverable",
    )

    integ = bundle["integ"]
    mod = bundle["mod"]
    best_a = mod["scenario_a_early"]["best_binary_model"]
    best_b = mod["scenario_b_midterm"]["best_binary_model"]

    _add_heading_bar(doc, "1. Executive Progress Summary (Weeks 1–8)")
    doc.add_paragraph(
        f"Following proposal approval in Week 4, the 7-member team completed Milestones 1 and 2 ahead of schedule. "
        f"We acquired and integrated the official UCI Student Performance datasets—Mathematics ({integ['math_rows']} records) "
        f"and Portuguese ({integ['portuguese_rows']} records)—into a unified schema of {integ['integrated_rows']} records "
        f"covering {integ['unique_student_entities']} distinct student entities ({integ['shared_student_pairs']} cross-subject pairs). "
        f"Zero missing values were confirmed across all 33 raw attributes."
    )
    doc.add_paragraph(
        "A working Python prototype has been built in 04_src/ implementing all Han, Kamber & Pei (3rd ed.) Chapter 2 foundations "
        "(attribute taxonomy, descriptive statistics, Five-Number Summary, 1.5×IQR outlier detection, and Mixed-Type Dissimilarity Matrix) "
        "alongside baseline Dual-Scenario predictive models and an initial interactive Streamlit interface."
    )

    _add_heading_bar(doc, "2. Completed Technical Artifacts & Course Theory Alignment")
    milestone_rows = [
        ["Dataset Acquisition & Integration", "Completed", f"395 Math + 649 Portuguese = {integ['integrated_rows']} integrated rows; student_group_id built"],
        ["Ch02 Attribute Taxonomy (33+1)", "Completed", "Classified into Nominal, Symmetric/Asymmetric Binary, Ordinal, and Ratio-Scaled Numeric"],
        ["Descriptive Stats & 1.5×IQR Outliers", "Completed", f"Five-Number Summary + Tukey fences; {bundle['out_sum']['absences_outliers_1_5x']} outliers flagged in absences"],
        ["Ch02 Mixed-Type Dissimilarity", "Completed", "Implemented Ch02 Slide 37 formula and compared against L1, L2, L_inf, and Cosine"],
        ["Prototype Predictive Models", "Completed", f"Scenario A best AUC={best_a['roc_auc']:.3f} ({best_a['model']}); Scenario B best AUC={best_b['roc_auc']:.3f}"],
        ["Streamlit Prototype UI", "In Progress (MVP Ready)", "5-tab interactive prototype operational for Week 8 walkthrough"],
    ]
    _add_styled_table(doc, ["Work Package", "Status", "Key Verified Output"], milestone_rows, col_widths=[2.0, 1.3, 3.4])

    _add_heading_bar(doc, "3. Preliminary Exploratory Data Analysis & Ch02 Findings")
    doc.add_paragraph(
        f"Across the integrated cohort of {integ['integrated_rows']} enrollments, the overall pass rate (G3 >= 10) is "
        f"{integ['pass_rate_pct']}% ({integ['pass_count']} passed, {integ['fail_at_risk_count']} at-risk/failing). "
        f"Mathematics exhibits a noticeably higher failure pressure (pass rate {integ['math_pass_rate_pct']}%) than Portuguese "
        f"({integ['portuguese_pass_rate_pct']}%). Tukey's 1.5×IQR rule identifies heavy right-skewness in absences "
        f"({bundle['out_sum']['absences_outliers_1_5x']} outlier records) and concentrates risk among students with prior failures."
    )
    _add_figure(doc, "01_grade_distributions_hist_kde.png", "Figure 1: Period Grade Distributions (G1, G2, G3) and Math vs Portuguese Comparison.", width_in=5.8)
    _add_figure(doc, "02_five_number_boxplots_outliers.png", "Figure 2: Five-Number Summary Boxplots and Tukey 1.5×IQR Outlier Fence on Absences.", width_in=5.8)

    _add_heading_bar(doc, "4. Prototype Baseline Metrics & Next-Phase Plan (Weeks 9–13)")
    proto_rows = []
    for _, r in bundle["bin_df"].iterrows():
        proto_rows.append([
            "Scenario A (Early)" if "Scenario A" in r["scenario"] else "Scenario B (Mid-Sem)",
            r["model"],
            f"{r['accuracy']:.3f}",
            f"{r['f1_at_risk']:.3f}",
            f"{r['roc_auc']:.3f}",
            f"{r['cv5_group_roc_auc_mean']:.3f}",
        ])
    _add_styled_table(
        doc,
        ["Scenario", "Model", "Accuracy", "F1 (At-Risk)", "ROC-AUC", "5-Fold Group AUC"],
        proto_rows,
        col_widths=[1.3, 1.5, 0.85, 0.95, 0.85, 1.25],
    )
    _add_figure(doc, "06_dissimilarity_heatmap_ch02.png", "Figure 3: Ch02 Mixed-Type Dissimilarity Matrix (10 Failing vs 10 Passing Students).", width_in=5.1)

    plan_rows = [
        ["Weeks 9–10", "Finalize K-Means personas (k=4), Apriori risk rules, and subject-specific Math vs Portuguese benchmarks", "Kareem & Arafa"],
        ["Week 11", "Complete automated unittest suite, Jupyter KDD walkthrough execution, and Streamlit batch CSV screener", "Zaid, Obada & Shurahbil"],
        ["Week 12", "Assemble 8-chapter Final Technical Report and polish 14 publication-grade 300-DPI figures", "Omar & Ali"],
        ["Week 13–15", "Submit Final Code & Report; rehearse 17-slide Presentation & Live Demo for Dr. Jawad Al-Rawashdeh", "All 7 Members"],
    ]
    _add_styled_table(doc, ["Timeline", "Remaining Planned Milestones", "Lead Owners"], plan_rows, col_widths=[1.1, 4.1, 1.5])

    out_path = PROGRESS_REPORT_DIR / "Progress_Report_Week8.docx"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"Saved Progress Report to {out_path}")
    return out_path


def generate_final_report(bundle: dict) -> Path:
    """Create the comprehensive 8-Chapter Final Technical Report (.docx)."""
    doc = _configure_base_doc()
    _add_bilingual_cover(
        doc,
        "Comprehensive Final Technical Report (8 Chapters)",
        "التقرير النهائي الشامل لمشروع تنقيب البيانات",
        "Week 13 Final Submission",
    )

    integ = bundle["integ"]
    mod = bundle["mod"]
    dissim = bundle["dissim"]
    kmeans = bundle["kmeans"]

    best_a_bin = mod["scenario_a_early"]["best_binary_model"]
    best_b_bin = mod["scenario_b_midterm"]["best_binary_model"]
    best_a_tier = mod["scenario_a_early"]["best_tier3_model"]
    best_b_tier = mod["scenario_b_midterm"]["best_tier3_model"]
    best_a_reg = mod["scenario_a_early"]["best_regression_model"]
    best_b_reg = mod["scenario_b_midterm"]["best_regression_model"]

    # Chapter 1
    _add_heading_bar(doc, "Chapter 1: Abstract and Introduction")
    _add_heading_bar(doc, "1.1 Abstract", level=2)
    doc.add_paragraph(
        f"Educational Data Mining (EDM) enables academic institutions to shift from reactive end-of-term grading to proactive "
        f"student support. In this project, we design, implement, and validate a leakage-free Knowledge Discovery in Databases (KDD) "
        f"pipeline on the UCI Student Performance dataset, integrating Mathematics ({integ['math_rows']} records) and Portuguese "
        f"({integ['portuguese_rows']} records) into {integ['integrated_rows']} student-course enrollments spanning "
        f"{integ['unique_student_entities']} distinct students ({integ['shared_student_pairs']} enrolled in both subjects). "
        f"Using group-aware splitting (GroupShuffleSplit and 5-Fold GroupKFold) to eliminate cross-subject identity leakage, "
        f"we evaluate Dual-Scenario prediction: Scenario A (Early Warning without G1/G2) and Scenario B (Mid-Semester with G1/G2). "
        f"In Scenario A, {best_a_bin['model']} achieves ROC-AUC = {best_a_bin['roc_auc']:.4f} (5-Fold Group CV AUC = {best_a_bin['cv5_group_roc_auc_mean']:.4f}, "
        f"At-Risk F1 = {best_a_bin['f1_at_risk']:.4f}), while in Scenario B, {best_b_bin['model']} achieves ROC-AUC = {best_b_bin['roc_auc']:.4f} "
        f"(At-Risk F1 = {best_b_bin['f1_at_risk']:.4f}) and {best_b_reg['model']} predicts final grades G3 with RMSE = {best_b_reg['rmse']:.4f} "
        f"and R² = {best_b_reg['r2']:.4f}. Beyond supervised prediction, we translate Han, Kamber & Pei (3rd ed.) Chapter 2 foundations "
        f"into executable code—covering the 33-attribute taxonomy, Five-Number Summary, 1.5×IQR outlier detection, and Mixed-Type Dissimilarity "
        f"Matrix—alongside K-Means student personas (k={kmeans['chosen_k']}) and Apriori risk association rules, deployed in an interactive 5-tab Streamlit application."
    )
    _add_heading_bar(doc, "1.2 Introduction & KDD Framework", level=2)
    doc.add_paragraph(
        "Early identification of academically vulnerable students is a high-impact problem in secondary and higher education. "
        "Guided by the 8-step KDD process from Han, Kamber & Pei (Chapter 1), our system progresses systematically from data selection, "
        "multi-source integration, and noise/outlier diagnostics through feature transformation, predictive and descriptive mining, "
        "rigorous group-aware evaluation, and live decision-support deployment."
    )

    # Chapter 2
    _add_heading_bar(doc, "Chapter 2: Problem Statement and Objectives")
    doc.add_paragraph(
        "Problem Statement: Standard grading policies evaluate final student outcomes (G3 in [0, 20], pass threshold >= 10) "
        "only after the semester concludes, leaving advisors without timely quantitative signals to intervene for at-risk learners. "
        "Moreover, many prior student-performance scripts suffer from two critical methodological flaws: (a) relying solely on midterm "
        "grades G1/G2, which masks early socio-behavioral warning signs, and (b) concatenating Math and Portuguese records without "
        "grouping shared students, causing cross-subject data leakage between training and test sets."
    )
    doc.add_paragraph(
        "Project Objectives:\n"
        "1. Integrate Math and Portuguese datasets cleanly while tracking the 382 cross-subject students via canonical demographic keys (`student_group_id`).\n"
        "2. Implement Han et al. Ch02 statistical, outlier (1.5×IQR), and Mixed-Type Dissimilarity equations directly in modular Python code.\n"
        "3. Formulate Dual-Scenario predictive models (Scenario A Early Warning vs Scenario B Mid-Semester) across Binary Classification, 3-Tier Risk Stratification, and Continuous G3 Regression.\n"
        "4. Uncover interpretable student personas (K-Means) and failure risk rules (Apriori) to guide targeted interventions.\n"
        "5. Deliver a tested, reproducible codebase, executed KDD notebook, and live 5-tab Streamlit decision-support tool."
    )

    # Chapter 3
    _add_heading_bar(doc, "Chapter 3: Literature Review")
    doc.add_paragraph(
        "Cortez and Silva (2008) introduced the UCI Student Performance dataset collected from two Portuguese secondary schools "
        "(Gabriel Pereira and Mousinho da Silveira) and benchmarked Decision Trees, Random Forests, Neural Networks, and Support Vector Machines "
        "on Mathematics and Portuguese separately. They demonstrated that past period grades (G1, G2) strongly drive G3 accuracy, while "
        "excluding G1/G2 makes socio-behavioral factors such as prior failures, absences, study time, and higher-education aspiration critical."
    )
    doc.add_paragraph(
        "Romero and Ventura (2020) surveyed Educational Data Mining (EDM) and Learning Analytics, emphasizing that predictive accuracy alone "
        "is insufficient for institutional adoption—models must provide interpretable risk factors, tiered alerts, and actionable recommendations. "
        "Han, Kamber & Pei (2011, Data Mining: Concepts and Techniques, 3rd ed.) establish the foundational data-type taxonomy, descriptive dispersion, "
        "Tukey boxplots, and the generalized Mixed-Type Dissimilarity equation (Ch02 Slide 37) essential for comparing heterogeneous student profiles. "
        "Our work bridges these strands by combining Cortez & Silva's UCI benchmark with strict group-aware cross-validation, Ch02 similarity retrieval, "
        "and dual-scenario deployment."
    )

    # Chapter 4
    _add_heading_bar(doc, "Chapter 4: Dataset Description and Data Preprocessing")
    doc.add_paragraph(
        f"The dataset comprises {integ['math_rows']} Mathematics and {integ['portuguese_rows']} Portuguese student records across 33 raw attributes, "
        f"integrated into {integ['integrated_rows']} rows with an added nominal `subject` feature. Matching on the 13 demographic/social key attributes "
        f"documented in UCI `student.txt` identifies {integ['shared_student_pairs']} students enrolled in both courses ({integ['unique_student_entities']} "
        f"unique student entities overall). Total missing values across all attributes: {integ['missing_values_total']}."
    )
    _add_heading_bar(doc, "4.1 Han et al. Ch02 Attribute Taxonomy (33 Raw + Integrated Subject)", level=2)
    tax_counts = bundle["tax"]["ch02_type"].value_counts().to_dict()
    tax_rows = [[k, str(v), ", ".join(bundle["tax"].loc[bundle["tax"]["ch02_type"] == k, "attribute"].tolist())] for k, v in tax_counts.items()]
    _add_styled_table(doc, ["Ch02 Attribute Type", "Count", "Attributes"], tax_rows, col_widths=[1.8, 0.6, 4.3])

    _add_heading_bar(doc, "4.2 Outlier Diagnostics (Tukey 1.5×IQR) & Feature Engineering", level=2)
    out_sub = bundle["outliers"][bundle["outliers"]["outlier_count_1_5x"] > 0]
    out_rows = [
        [r["attribute"], f"{r['Q1']:.2f}", f"{r['Q3']:.2f}", f"{r['IQR']:.2f}", f"[{r['lower_fence_1_5x']:.1f}, {r['upper_fence_1_5x']:.1f}]", f"{int(r['outlier_count_1_5x'])} ({r['outlier_pct_1_5x']}%)"]
        for _, r in out_sub.iterrows()
    ]
    _add_styled_table(doc, ["Attribute", "Q1", "Q3", "IQR", "1.5×IQR Fences", "Outliers (%)"], out_rows, col_widths=[1.1, 0.7, 0.7, 0.7, 2.0, 1.5])
    doc.add_paragraph(
        "Outliers in `absences` (e.g., up to 75 absences) and `failures` represent genuine high-risk educational phenomena rather than sensor noise; "
        "therefore, they are retained and captured via robust `StandardScaler` + tree ensembles and an interpretable binary indicator (`high_absences = absences >= 10`). "
        "All preprocessing transformations (`SimpleImputer`, `StandardScaler`, `OneHotEncoder`) are encapsulated inside scikit-learn `Pipeline` objects "
        "fit exclusively on training folds after `GroupShuffleSplit` (Train: "
        f"{mod['split_info']['train_records']} rows / {mod['split_info']['train_unique_groups']} groups; Test: {mod['split_info']['test_records']} rows / "
        f"{mod['split_info']['test_unique_groups']} groups; Group Overlap = {mod['split_info']['group_overlap']})."
    )

    _add_heading_bar(doc, "4.3 Han et al. Ch03 Data Preprocessing Theory: Chi-Square, Covariance, Normalization & Binning", level=2)
    doc.add_paragraph(
        "To align directly with Chapter 3 (Data Preprocessing) lecture modules, we run Pearson Chi-Square tests for nominal/binary "
        "attribute redundancy against academic failure (`at_risk`), compute population covariance `Cov(A, B) = E(AB) - mean(A)*mean(B)` "
        "alongside Pearson r, and benchmark Min-Max, Z-Score, Decimal Scaling (`j = 2` on `absences` up to 75), and Equal-Width / Equal-Frequency "
        "bin-mean smoothing."
    )
    chi_rows = [
        [
            r["attribute"],
            str(r["categories"]),
            f"{r['chi2_stat']:.2f}",
            str(r["dof"]),
            f"{r['p_value']:.4f}",
            f"{r['cramers_v']:.3f}",
            "p < 0.001" if r["significant_0_001"] else ("p < 0.05" if r["significant_0_05"] else "Not Sig."),
        ]
        for _, r in bundle["chi_df"].head(8).iterrows()
    ]
    _add_styled_table(
        doc,
        ["Attribute (Ch03 Chi-Square)", "Cats", "χ² Stat", "df", "p-value", "Cramer V", "Significance"],
        chi_rows,
        col_widths=[1.6, 0.55, 0.85, 0.45, 0.85, 0.85, 1.55],
    )
    norm_rows = [
        [
            n["attribute"],
            f"[{n['raw_min']:.0f}, {n['raw_max']:.0f}]",
            f"[{n['min_max_range'][0]:.1f}, {n['min_max_range'][1]:.1f}]",
            f"[{n['z_score_range'][0]:.2f}, {n['z_score_range'][1]:.2f}]",
            f"j={n['decimal_scaling_j']} -> [{n['decimal_scaling_range'][0]:.2f}, {n['decimal_scaling_range'][1]:.2f}]",
        ]
        for n in bundle["norm_bin"]["normalization_comparison"]
    ]
    _add_styled_table(
        doc,
        ["Attribute", "Raw Range", "Min-Max [0,1]", "Z-Score Range", "Decimal Scaling (10^j)"],
        norm_rows,
        col_widths=[0.9, 1.15, 1.15, 1.45, 2.05],
    )

    # Chapter 5
    _add_heading_bar(doc, "Chapter 5: Exploratory Data Analysis and Visualization")
    doc.add_paragraph(
        f"Across the 1,044 integrated enrollments, overall pass rate (G3 >= 10) is {integ['pass_rate_pct']}% ({integ['pass_count']} passed, "
        f"{integ['fail_at_risk_count']} at-risk). Three-tier risk stratification yields: Low Risk (G3>=14): {integ['risk_tier_counts'].get('Low Risk', 0)}, "
        f"Medium Risk (10<=G3<=13): {integ['risk_tier_counts'].get('Medium Risk', 0)}, High Risk (G3<10): {integ['risk_tier_counts'].get('High Risk', 0)}."
    )
    desc_rows = [
        [r["attribute"], f"{r['mean']:.2f}", f"{r['trimmed_mean_10pct']:.2f}", f"{r['median']:.1f}", f"{r['std']:.2f}", f"{r['skewness']:.2f}", f"[{r['min']:.0f}, {r['Q1']:.1f}, {r['median']:.1f}, {r['Q3']:.1f}, {r['max']:.0f}]"]
        for _, r in bundle["desc"].head(8).iterrows()
    ]
    _add_styled_table(
        doc,
        ["Attribute", "Mean", "10% Trim", "Median", "Std", "Skew", "Five-Number [Min, Q1, Med, Q3, Max]"],
        desc_rows,
        col_widths=[0.95, 0.65, 0.75, 0.65, 0.65, 0.65, 2.4],
    )
    _add_figure(doc, "01_grade_distributions_hist_kde.png", "Figure 5.1: Grade Distributions (G1, G2, G3) and Subject Histogram.", width_in=5.8)
    _add_figure(doc, "02_five_number_boxplots_outliers.png", "Figure 5.2: Five-Number Summary Boxplots & 1.5×IQR Outlier Fences.", width_in=5.8)
    _add_figure(doc, "03_quantile_and_qq_plots.png", "Figure 5.3: Quantile Plot of G3 and Normal Q-Q Diagnostics.", width_in=5.8)
    _add_figure(doc, "04_correlation_heatmap.png", "Figure 5.4: Pearson Correlation Matrix Across Numeric & Ordinal Features.", width_in=5.5)
    _add_figure(doc, "05_scatter_and_risk_factors.png", "Figure 5.5: Key Academic & Behavioral Risk Drivers.", width_in=5.8)

    _add_heading_bar(doc, "5.1 Ch02 Mixed-Type Dissimilarity Matrix (Slide 37) vs Minkowski & Cosine", level=2)
    doc.add_paragraph(
        f"Evaluating Han et al.'s Mixed-Type Dissimilarity formula on a balanced 20-student cohort (10 At-Risk vs 10 Passing) yields "
        f"within-fail mean dissimilarity = {dissim['sample_20_mixed_dissimilarity_within_fail_mean']:.4f}, within-pass mean = "
        f"{dissim['sample_20_mixed_dissimilarity_within_pass_mean']:.4f}, and between-group mean = {dissim['sample_20_mixed_dissimilarity_between_groups_mean']:.4f}. "
        f"Table 5.2 compares Ch02 Mixed Dissimilarity against standardized Minkowski (L1, L2, L_inf) and Cosine distances."
    )
    d_rows = [
        [r["metric"], f"{r['mean_distance']:.4f}", f"{r['std_distance']:.4f}", f"{r['min_distance']:.4f}", f"{r['max_distance']:.4f}", f"{r['pearson_corr_with_ch02_mixed']:.4f}"]
        for _, r in bundle["dissim_comp"].iterrows()
    ]
    _add_styled_table(doc, ["Distance Metric", "Mean", "Std", "Min", "Max", "Corr w/ Ch02"], d_rows, col_widths=[2.1, 0.85, 0.85, 0.85, 0.85, 1.2])
    _add_figure(doc, "06_dissimilarity_heatmap_ch02.png", "Figure 5.6: Ch02 Mixed-Type Dissimilarity Heatmap (10 Fail vs 10 Pass).", width_in=5.1)

    # Chapter 6
    _add_heading_bar(doc, "Chapter 6: Data Mining Methodology and Algorithms")
    doc.add_paragraph(
        "To reflect authentic educational deployment points, we implement a Dual-Scenario modeling architecture:\n"
        "• Scenario A (Early Warning — 30 raw + 6 engineered = 36 features): Excludes G1 and G2 strictly, enabling intervention at semester start.\n"
        "• Scenario B (Mid-Semester — 32 raw + 9 engineered = 41 features): Incorporates G1, G2, average prior grade, grade trend (G2 - G1), and zero-grade flags.\n"
        "We benchmark five classification families (Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, MLP Neural Network) "
        "with class-balanced weighting for binary At-Risk detection (`G3 < 10`) and 3-Tier Risk classification, plus five regressors "
        "(Ridge, Decision Tree, Random Forest, Gradient Boosting, SVR) for G3 grade prediction, validated via 5-Fold GroupKFold CV. "
        "Descriptive mining applies K-Means clustering (k=2..8 sweep) and Apriori association rule mining (Support, Confidence, Lift)."
    )

    # Chapter 7
    _add_heading_bar(doc, "Chapter 7: Experimental Results and Evaluation")
    _add_heading_bar(doc, "7.1 Dual-Scenario Binary Classification (Target: At-Risk G3 < 10)", level=2)
    b_rows = [
        [
            "Scenario A (Early)" if "Scenario A" in r["scenario"] else "Scenario B (Mid-Sem)",
            r["model"],
            f"{r['accuracy']:.4f}",
            f"{r['precision_at_risk']:.4f}",
            f"{r['recall_at_risk']:.4f}",
            f"{r['f1_at_risk']:.4f}",
            f"{r['roc_auc']:.4f}",
            f"{r['cv5_group_roc_auc_mean']:.4f}",
        ]
        for _, r in bundle["bin_df"].iterrows()
    ]
    _add_styled_table(
        doc,
        ["Scenario", "Model", "Acc", "Prec", "Rec", "F1", "AUC", "5F-CV AUC"],
        b_rows,
        col_widths=[1.2, 1.45, 0.65, 0.65, 0.65, 0.65, 0.65, 0.8],
    )
    _add_figure(doc, "07_classification_model_comparison.png", "Figure 7.1: Dual-Scenario Binary Classification Comparison (ROC-AUC & At-Risk F1).", width_in=5.9)
    _add_figure(doc, "08_roc_curves_dual_scenario.png", "Figure 7.2: Holdout Test ROC Curves Across All Five Classifiers.", width_in=5.9)
    _add_figure(doc, "09_confusion_matrices_best_models.png", "Figure 7.3: Confusion Matrices for Selected Best Models.", width_in=5.9)

    _add_heading_bar(doc, "7.1b Han et al. Ch08 / Course Ch04 Theory: ID3, C4.5, CART, IF-THEN Rules & Extended Diagnostics", level=2)
    doc.add_paragraph(
        "Implementing Chapter 4 (Classification) attribute selection measures explicitly on Scenario A discrete attributes highlights "
        "classic textbook theory: ID3 Information Gain favors multivalued `failures_level` (3 values, Gain = 0.0889), whereas C4.5 Gain Ratio "
        "penalizes higher SplitInfo (`0.8325` vs `0.6697`) and selects `has_prior_failures` (`GainRatio = 0.1258`) alongside CART Gini reduction "
        "(`ΔGini = 0.0467`) as the root splitting attribute."
    )
    asm_rows = [
        [
            r["attribute"],
            str(r["distinct_values"]),
            f"{r['gain_id3']:.4f} (#{r['rank_id3']})",
            f"{r['split_info']:.4f}",
            f"{r['gain_ratio_c45']:.4f} (#{r['rank_c45']})",
            f"{r['delta_gini_cart']:.4f} (#{r['rank_cart']})",
            str(r["cart_best_split"]),
        ]
        for _, r in bundle["asm_df"].head(7).iterrows()
    ]
    _add_styled_table(
        doc,
        ["Scenario A Attribute", "Vals", "ID3 Gain (Rank)", "SplitInfo", "C4.5 GainRatio (Rank)", "CART ΔGini (Rank)", "CART Split"],
        asm_rows,
        col_widths=[1.3, 0.45, 1.05, 0.75, 1.25, 1.15, 0.75],
    )
    tr_rows = [
        [
            r["rule_id"],
            r["rule_if_then"],
            f"{r['test_coverage']:.3f}",
            f"{r['test_accuracy']:.3f}",
            f"{r['full_coverage']:.3f}",
            f"{r['full_accuracy']:.3f}",
        ]
        for _, r in bundle["tree_rules_df"].iterrows()
    ]
    _add_styled_table(
        doc,
        ["ID", "Extracted IF-THEN Decision Tree Rule", "Test Cov", "Test Acc", "Full Cov", "Full Acc"],
        tr_rows,
        col_widths=[0.45, 3.65, 0.65, 0.65, 0.65, 0.65],
    )
    ext_rows = [
        [
            "Scenario A (Early)" if "Scenario A" in r["scenario"] else "Scenario B (Mid-Sem)",
            r["best_model"],
            f"{r['train_accuracy']:.4f}",
            f"{r['test_accuracy']:.4f}",
            f"{r['test_error_rate']:.4f}",
            f"{r['sensitivity_tpr']:.4f}",
            f"{r['specificity_tnr']:.4f}",
            f"{r['train_test_gap']:.4f}",
        ]
        for _, r in bundle["ext_eval_df"].iterrows()
    ]
    _add_styled_table(
        doc,
        ["Scenario", "Best Classifier", "Train Acc", "Test Acc", "Error Rate", "Sensitivity", "Specificity", "Train-Test Gap"],
        ext_rows,
        col_widths=[1.15, 1.25, 0.7, 0.7, 0.7, 0.75, 0.75, 0.7],
    )

    _add_heading_bar(doc, "7.2 3-Tier Risk Stratification & G3 Regression Results", level=2)
    t_rows = [
        [
            "Scenario A" if "Scenario A" in r["scenario"] else "Scenario B",
            r["model"],
            f"{r['accuracy']:.4f}",
            f"{r['macro_f1']:.4f}",
            f"{r['weighted_f1']:.4f}",
        ]
        for _, r in bundle["tier_df"].iterrows()
    ]
    _add_styled_table(doc, ["Scenario", "Model (3-Tier Risk)", "Accuracy", "Macro F1", "Weighted F1"], t_rows, col_widths=[1.1, 2.0, 1.2, 1.2, 1.2])

    r_rows = [
        [
            "Scenario A" if "Scenario A" in r["scenario"] else "Scenario B",
            r["model"],
            f"{r['mae']:.4f}",
            f"{r['rmse']:.4f}",
            f"{r['r2']:.4f}",
            f"{r['cv5_group_rmse_mean']:.4f}",
        ]
        for _, r in bundle["reg_df"].iterrows()
    ]
    _add_styled_table(doc, ["Scenario", "Regressor (G3 0–20)", "MAE", "RMSE", "R²", "5F-CV RMSE"], r_rows, col_widths=[1.0, 1.8, 0.9, 0.9, 0.9, 1.2])
    _add_figure(doc, "10_regression_comparison_and_residuals.png", "Figure 7.4: Regression RMSE, Predicted vs Actual G3, and Residual Diagnostics.", width_in=5.9)

    _add_heading_bar(doc, "7.3 Feature Importance & Subject-Specific Comparison (Math vs Portuguese)", level=2)
    doc.add_paragraph(
        f"In Scenario A (Early Warning), top predictive drivers are prior failures, school/home support context, absences, study time, and parental education. "
        f"In Scenario B (Mid-Semester), `G2`, `avg_prior_grade`, and `G1` dominate predictive variance, confirming Cortez & Silva (2008). "
        f"Subject-level Random Forest comparison confirms consistent generalization across Mathematics and Portuguese cohorts."
    )
    s_rows = [
        [r["dataset_scope"], r["scenario"], f"{r['binary_accuracy']:.4f}", f"{r['binary_f1_at_risk']:.4f}", f"{r['binary_roc_auc']:.4f}", f"{r['reg_rmse']:.4f}", f"{r['reg_r2']:.4f}"]
        for _, r in bundle["subj_df"].iterrows()
    ]
    _add_styled_table(doc, ["Scope", "Scenario", "Acc", "F1", "AUC", "RMSE", "R²"], s_rows, col_widths=[1.45, 1.35, 0.75, 0.75, 0.75, 0.8, 0.85])
    _add_figure(doc, "11_feature_importance_comparison.png", "Figure 7.5: Top-10 Drivers in Scenario A vs Scenario B.", width_in=5.9)
    _add_figure(doc, "14_subject_comparison_math_vs_por.png", "Figure 7.6: Random Forest Generalization Across Math vs Portuguese.", width_in=5.8)

    _add_heading_bar(doc, "7.4 Descriptive Mining: K-Means Personas & Apriori Association Rules", level=2)
    p_rows = [
        [p["persona_label"], str(p["count"]), f"{p['pct_of_total']}%", f"{p['mean_G3']:.2f}", f"{p['fail_rate_pct']}%", f"{p['mean_failures']:.2f}", f"{p['mean_absences']:.2f}"]
        for p in kmeans["personas"]
    ]
    _add_styled_table(doc, ["Student Persona (k=4)", "Count", "%", "Mean G3", "Fail %", "Mean Failures", "Mean Absences"], p_rows, col_widths=[2.3, 0.6, 0.6, 0.75, 0.7, 0.85, 0.9])
    _add_figure(doc, "12_kmeans_elbow_silhouette_personas.png", "Figure 7.7: K-Means Elbow/Silhouette Selection & 2D PCA Student Personas.", width_in=5.9)

    rule_rows = [
        [r["antecedent"], r["consequent"], f"{r['support']:.3f}", f"{r['confidence']:.3f}", f"{r['lift']:.3f}"]
        for _, r in bundle["rules_df"].head(10).iterrows()
    ]
    _add_styled_table(doc, ["Antecedent", "Consequent", "Support", "Confidence", "Lift"], rule_rows, col_widths=[2.6, 1.4, 0.85, 0.95, 0.9])
    _add_figure(doc, "13_association_rules_risk_lift.png", "Figure 7.8: Top-10 Apriori Association Rules Ranked by Lift.", width_in=5.8)

    # Chapter 8
    _add_heading_bar(doc, "Chapter 8: Conclusion and Future Work")
    doc.add_paragraph(
        "Conclusion: This project delivered a complete, reproducible Educational Data Mining solution grounded in Han, Kamber & Pei (3rd ed.). "
        f"By separating Scenario A ({best_a_bin['model']} AUC={best_a_bin['roc_auc']:.3f}) from Scenario B ({best_b_bin['model']} AUC={best_b_bin['roc_auc']:.3f}, "
        f"Regression R²={best_b_reg['r2']:.3f}) and enforcing strict student-group isolation across 1,044 integrated records, "
        "educators gain both day-one early-warning alerts and high-precision mid-semester grade forecasts. Descriptive K-Means personas and Apriori rules "
        "translate model predictions into concrete advising actions, deployed both as a local Streamlit prototype and as a live production cloud web application "
        "(https://student-academic-performance-five.vercel.app) built with Next.js, interactive Recharts visualizations, Vercel serverless APIs, and Neon PostgreSQL."
    )
    doc.add_paragraph(
        "Future Work:\n"
        "• Incorporate temporal LMS interaction logs (assignment submission timestamps, forum activity) for weekly dynamic risk updates.\n"
        "• Integrate SHAP local explanations alongside Ch02 nearest-neighbor case retrieval for deeper advisor transparency.\n"
        "• Validate calibration and fairness across additional university cohorts and longitudinal multi-year semesters."
    )

    _add_heading_bar(doc, "References")
    refs = [
        "1. Han, J., Kamber, M., & Pei, J. (2011). Data Mining: Concepts and Techniques (3rd ed.). Morgan Kaufmann.",
        "2. Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. Proceedings of 5th FUture BUsiness TEChnology Conference (FUBUTEC 2008), pp. 5–12.",
        "3. Romero, C., & Ventura, S. (2020). Educational data mining and learning analytics: An updated survey. WIREs Data Mining and Knowledge Discovery, 10(3), e1355.",
        "4. Pedregosa, F., et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
    ]
    for ref in refs:
        doc.add_paragraph(ref)

    out_path = FINAL_REPORT_DIR / "Final_Report_Student_Performance.docx"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"Saved Final Report to {out_path}")
    return out_path


def generate_all_reports() -> tuple[Path, Path]:
    bundle = _load_metrics_bundle()
    p1 = generate_progress_report(bundle)
    p2 = generate_final_report(bundle)
    return p1, p2


if __name__ == "__main__":
    generate_all_reports()
