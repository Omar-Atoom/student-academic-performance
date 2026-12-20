"""Fill both new official Jerash University templates (M1 PBL Proposal & 5-Chapter Final Report)."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import List, Sequence

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import (
    COURSE_INFO,
    FIGURES_DIR,
    FINAL_REPORT_DIR,
    METRICS_DIR,
    PROJECT_ROOT,
    PROPOSAL_DIR,
    TEAM_MEMBERS,
)

LIVE_URL = "https://student-academic-performance-five.vercel.app"
M1_TEMPLATE = PROJECT_ROOT / "مقترح مشروع التعلم القائم على المشروع.docx"
REPORT_TEMPLATE = PROJECT_ROOT / "Course-Project-Report-Template.docx"

M1_OUTPUT = PROPOSAL_DIR / "مقترح_مشروع_التعلم_القائم_على_المشروع_M1_المعبأ.docx"
REPORT_OUTPUT = FINAL_REPORT_DIR / "Final_Report_Jerash_University_Official.docx"

# Sequential team order matching presentation & website flow (Tab 1 -> Tab 4)
SEQUENTIAL_ROLES = [
    ("232414", "قائد الفريق، الكود والباك إند والـ Live Demo", "Team Lead, Full-Stack Code, FastAPI/Next.js APIs, Neon DB & Tests", 22),
    ("242038", "وصف البيانات وتصنيف الخصائص (Tab 1)", "Dataset Acquisition, Literature Review & Ch. 2 33-Attribute Taxonomy", 13),
    ("230762", "التحليل الاستكشافي والرسوم التفاعلية (Tab 1)", "Exploratory Data Analysis (EDA), Distributions & Risk Visualizations", 13),
    ("221780", "التصنيف والتنبؤ الفردي (Tab 2)", "Dual-Scenario Classification (Random Forest), Ch. 4 ID3/C4.5/CART & Rules", 13),
    ("230165", "دمج البيانات ومنع التسرب والشذوذ (Tab 3)", "Multi-File Integration, Group Splitting, 1.5xIQR Outliers & Ch. 3 Stats", 13),
    ("231583", "العنقدة K-Means وقواعد Apriori (Tab 3)", "Unsupervised K-Means Student Personas (k=4) & Apriori Risk Rules", 13),
    ("231770", "الانحدار ومقارنة النماذج وفحص CSV (Tab 4)", "G3 Grade Regression, 5-Fold Group CV Evaluation & Batch CSV Screening", 13),
]


def _ordered_team() -> List[dict]:
    by_id = {m["student_id"]: m for m in TEAM_MEMBERS}
    ordered = []
    for idx, (sid, role_ar, role_en, pct) in enumerate(SEQUENTIAL_ROLES, start=1):
        base = dict(by_id[sid])
        base["seq_idx"] = idx
        base["m1_role_ar"] = role_ar
        base["rep_role_en"] = role_en
        base["contrib_pct"] = pct
        ordered.append(base)
    return ordered


def _set_rtl_para(p: Paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT) -> None:
    p.alignment = align
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        pPr.append(OxmlElement("w:bidi"))


def _add_rtl_run(p: Paragraph, text: str, bold: bool = False, size_pt: float = 10.5, color_hex: str = "1E293B"):
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Calibri"
    r.font.size = Pt(size_pt)
    r.font.color.rgb = RGBColor.from_string(color_hex)
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for k in ("ascii", "hAnsi", "cs"):
        rFonts.set(qn(f"w:{k}"), "Calibri")
    rFonts.set(qn("w:hint"), "cs")
    if rPr.find(qn("w:rtl")) is None:
        rPr.append(OxmlElement("w:rtl"))
    szCs = rPr.find(qn("w:szCs"))
    if szCs is None:
        szCs = OxmlElement("w:szCs")
        rPr.append(szCs)
    szCs.set(qn("w:val"), str(int(size_pt * 2)))
    return r


def _set_cell_text_preserve_format(cell, text: str, rtl: bool = False, center: bool = False, bold: bool | None = None) -> None:
    """Replace text in cell's first paragraph while preserving template borders/font styling."""
    for extra in list(cell.paragraphs)[1:]:
        extra._element.getparent().remove(extra._element)
    p = cell.paragraphs[0]
    if p.runs:
        first = p.runs[0]
        first.text = text
        if bold is not None:
            first.bold = bold
        for extra_r in list(p.runs)[1:]:
            extra_r._element.getparent().remove(extra_r._element)
    else:
        if rtl:
            _add_rtl_run(p, text, bold=bool(bold), size_pt=10.5)
        else:
            r = p.add_run(text)
            if bold is not None:
                r.bold = bold
    if rtl:
        _set_rtl_para(p, WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.RIGHT)
    elif center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def _set_paragraph_text_preserve_format(p: Paragraph, text: str, rtl: bool = False, bold: bool | None = None) -> None:
    if p.runs:
        p.runs[0].text = text
        if bold is not None:
            p.runs[0].bold = bold
        for extra_r in list(p.runs)[1:]:
            extra_r._element.getparent().remove(extra_r._element)
    else:
        if rtl:
            _add_rtl_run(p, text, bold=bool(bold), size_pt=11.0)
        else:
            r = p.add_run(text)
            if bold is not None:
                r.bold = bold
    if rtl:
        _set_rtl_para(p)


def _insert_paragraph_after(anchor_p: Paragraph, text: str, rtl: bool = False, size_pt: float = 10.5, bold: bool = False, color_hex: str = "1E293B") -> Paragraph:
    new_p_el = OxmlElement("w:p")
    anchor_p._p.addnext(new_p_el)
    new_p = Paragraph(new_p_el, anchor_p._parent)
    new_p.paragraph_format.space_before = Pt(3)
    new_p.paragraph_format.space_after = Pt(5)
    new_p.paragraph_format.line_spacing = 1.25
    if rtl:
        _set_rtl_para(new_p)
        _add_rtl_run(new_p, text, bold=bold, size_pt=size_pt, color_hex=color_hex)
    else:
        new_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = new_p.add_run(text)
        r.bold = bold
        r.font.name = "Calibri"
        r.font.size = Pt(size_pt)
        r.font.color.rgb = RGBColor.from_string(color_hex)
    return new_p


def _insert_picture_after(anchor_p: Paragraph, img_name: str, caption: str, width_in: float = 5.9) -> Paragraph:
    img_path = FIGURES_DIR / img_name
    if not img_path.exists():
        return anchor_p
    p_img_el = OxmlElement("w:p")
    anchor_p._p.addnext(p_img_el)
    p_img = Paragraph(p_img_el, anchor_p._parent)
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap_el = OxmlElement("w:p")
    p_img._p.addnext(p_cap_el)
    p_cap = Paragraph(p_cap_el, anchor_p._parent)
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(6)
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(9.5)
    rc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    return p_cap


def _ensure_table_data_rows(tbl, target_data_rows: int) -> None:
    """Clone last data row cleanly so tables with 2-4 template rows can hold 5-8 rows."""
    while len(tbl.rows) - 1 < target_data_rows:
        new_tr = copy.deepcopy(tbl.rows[-1]._tr)
        tbl._tbl.append(new_tr)
    while len(tbl.rows) - 1 > target_data_rows:
        last_tr = tbl.rows[-1]._tr
        tbl._tbl.remove(last_tr)


def fill_m1_pbl_proposal() -> Path:
    """Fill Jerash University's new M1 PBL Arabic Proposal template."""
    if not M1_TEMPLATE.exists():
        raise FileNotFoundError(f"Missing M1 template: {M1_TEMPLATE}")

    doc = Document(str(M1_TEMPLATE))
    team = _ordered_team()

    # Check Computer Science box in P3
    for run in doc.paragraphs[3].runs:
        if "☐" in run.text:
            run.text = run.text.replace("☐", "☑")
            break

    # Table 0 (3x4, RTL visual order): course metadata
    t0 = doc.tables[0]
    _set_cell_text_preserve_format(t0.rows[0].cells[2], COURSE_INFO["course_name_ar"], rtl=True, bold=True)
    _set_cell_text_preserve_format(t0.rows[0].cells[0], COURSE_INFO["course_code"], rtl=True, bold=True)
    _set_cell_text_preserve_format(t0.rows[1].cells[2], COURSE_INFO["instructor_ar"], rtl=True)
    _set_cell_text_preserve_format(t0.rows[1].cells[0], COURSE_INFO["section"], rtl=True, center=True)
    _set_cell_text_preserve_format(t0.rows[2].cells[2], "الأول", rtl=True)
    _set_cell_text_preserve_format(t0.rows[2].cells[0], "2026 / 2027", rtl=True, center=True)

    # Table 1 (8x5, RTL): 7 team members in sequential speaking order
    t1 = doc.tables[1]
    for idx, m in enumerate(team, start=1):
        row = t1.rows[idx]
        _set_cell_text_preserve_format(row.cells[4], str(idx), rtl=True, center=True)
        _set_cell_text_preserve_format(row.cells[3], m["name_ar"], rtl=True, bold=(idx == 1))
        _set_cell_text_preserve_format(row.cells[2], m["student_id"], rtl=True, center=True)
        _set_cell_text_preserve_format(row.cells[1], m["m1_role_ar"], rtl=True)
        _set_cell_text_preserve_format(row.cells[0], "", rtl=True)  # Handwritten signature

    # Table 2 (2x2, RTL): Arabic and English Titles
    t2 = doc.tables[2]
    _set_cell_text_preserve_format(t2.rows[0].cells[0], COURSE_INFO["project_title_ar"], rtl=True, bold=True)
    _set_cell_text_preserve_format(t2.rows[1].cells[0], COURSE_INFO["project_title_en"], rtl=False, bold=True)

    # Insert RTL responses after P10, P11, P13, P14 without altering template shapes in those heading paragraphs
    p10_text = (
        "المشكلة: يتعثر أو يرسب نحو 22% من الطلبة (G3 < 10 من 20) نتيجة تداخل عوامل دراسية وسلوكية وأسرية، "
        "وغالباً ما يُكتشف التعثر متأخراً في نهاية الفصل بعد فوات فرصة التدخل المبكر. كما أن دمج بيانات أكثر من مادة دون فصل هوية الطلبة المشتركين يؤدي إلى تسرب البيانات (Data Leakage).\n"
        "الأهداف: (1) دمج بيانات UCI للرياضيات (395 سجلاً) والبرتغالية (649 سجلاً) في 1,044 سجلاً مع عزل الطلبة المشتركين الـ 370 ومنع التسرب بنسبة 0%؛ "
        "(2) بناء نظام تنبؤ مزدوج: Scenario A للإنذار المبكر بدون علامات G1/G2، و Scenario B لمتابعة منتصف الفصل؛ "
        "(3) اكتشاف المجموعات الطلابية (K-Means) وقواعد الخطر (Apriori)؛ "
        f"(4) توفير تطبيق ويب تفاعلي حي ({LIVE_URL}) للمرشد الأكاديمي."
    )
    p11_text = (
        "يغطي المشروع مخرجات تعلم مادة تنقيب البيانات استناداً لكتاب Han, Kamber & Pei (3rd ed.): "
        "• الوحدة/الفصل 1 (KDD): تطبيق عملية اكتشاف المعرفة كاملةً من اختيار البيانات ودمجها حتى النشر. "
        "• الفصل 2 (Data Understanding): تصنيف الخصائص الـ 33 (Nominal, Binary, Ordinal, Numeric)، ملخص الأرقام الخمسة، كشف القيم الشاذة بقاعدة 1.5×IQR، وحساب مصفوفة التشابه للبيانات المختلطة. "
        "• الفصل 3 (Data Preprocessing): حل مشكلة مطابقة الكيانات (Entity Identification)، اختبار Chi-Square للخصائص الفئوية، التباين والارتباط، التطبيع الثلاثي (Min-Max, Z-Score, Decimal Scaling)، والتجزئة (Binning). "
        "• الفصل 4 / الكتاب Ch. 8 (Classification & Prediction): مقارنة 5 خوارزميات تصنيف و5 انحدار عبر 5-Fold Group CV، مقارنة معايير ID3 (Gain) و C4.5 (Gain Ratio) و CART (Gini)، استخراج قواعد IF-THEN وحساب Coverage و Accuracy، ومقاييس Confusion Matrix و Sensitivity و Specificity و ROC-AUC، إضافةً لعنقدة K-Means وقواعد Apriori."
    )
    p13_text = (
        "• المعالجة والنمذجة: Python 3.15، ومكتبات pandas و numpy و scikit-learn و scipy و matplotlib و seaborn و joblib و Jupyter Notebook، مع 10 اختبارات وحدة آلية (unittest).\n"
        "• تطبيق الويب والباك إند وقاعدة البيانات: Next.js 15 + React + Tailwind CSS + Recharts للواجهة والرسوم التفاعلية وواجهات APIs، منشورة على Vercel ومربوطة بقاعدة بيانات Neon PostgreSQL لحفظ سجل التوقعات، مع تطبيق Streamlit محلي كخطة بديلة."
    )
    p14_text = (
        "• المرحلة 1 (M1 — الأسبوع 4): اعتماد المقترح وتجهيز بيانات UCI وتصنيف الخصائص ومنع تسرب البيانات.\n"
        "• المرحلة 2 (M2 — الأسبوع 8): تسليم التقرير المرحلي والتحليل الاستكشافي EDA والنسخة الأولية من النماذج.\n"
        "• المرحلة 3 (M3 — الأسبوع 13): إتمام النمذجة وتطبيق نظريات Ch. 3 و Ch. 4 والاختبارات الآلية (10/10) والتقرير النهائي.\n"
        "• المرحلة 4 (M4 — الأسبوع 14–15): العرض التقديمي (14 شريحة متسلسلة Tab 1→4) والمناقشة والتطبيق الحي — "
        "توزيع المهام: عمر العتوم (القيادة والكود والباك إند والـ Live Demo)، علي عتوم (البيانات والخصائص Tab 1)، عباده الراعوش (الرسوم EDA Tab 1)، "
        "عرفه حلاوه (التصنيف Tab 2)، زيد الحراحشه (منع التسرب والشذوذ Tab 3)، كريم زريقات (المجموعات والقواعد Tab 3)، شرحبيل علوان (الانحدار وفحص CSV Tab 4)."
    )

    _insert_paragraph_after(doc.paragraphs[10], p10_text, rtl=True, size_pt=10.5)
    _insert_paragraph_after(doc.paragraphs[11], p11_text, rtl=True, size_pt=10.5)
    _insert_paragraph_after(doc.paragraphs[13], p13_text, rtl=True, size_pt=10.5)
    _insert_paragraph_after(doc.paragraphs[14], p14_text, rtl=True, size_pt=10.5)

    M1_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(M1_OUTPUT))
    return M1_OUTPUT


def fill_jerash_final_report() -> Path:
    """Fill Jerash University's official 5-chapter Course Project Report template."""
    if not REPORT_TEMPLATE.exists():
        raise FileNotFoundError(f"Missing report template: {REPORT_TEMPLATE}")

    with open(METRICS_DIR / "data_integration_summary.json", encoding="utf-8") as f:
        integ = json.load(f)
    with open(METRICS_DIR / "modeling_results.json", encoding="utf-8") as f:
        mod = json.load(f)
    with open(METRICS_DIR / "kmeans_personas.json", encoding="utf-8") as f:
        kmeans = json.load(f)
    with open(METRICS_DIR / "ch03_ch04_theory_summary.json", encoding="utf-8") as f:
        ch34 = json.load(f)
    ext_df = pd.read_csv(METRICS_DIR / "ch04_extended_evaluation.csv")

    best_a = mod["scenario_a_early"]["best_binary_model"]
    best_b = mod["scenario_b_midterm"]["best_binary_model"]
    best_ra = mod["scenario_a_early"]["best_regression_model"]
    best_rb = mod["scenario_b_midterm"]["best_regression_model"]
    ext_a = ext_df.iloc[0]
    ext_b = ext_df.iloc[1]

    doc = Document(str(REPORT_TEMPLATE))
    team = _ordered_team()
    course_label = f"{COURSE_INFO['course_code']}: {COURSE_INFO['course_name_en']}"

    # Update footer course placeholder cleanly while keeping WORD PAGE field
    for sec in doc.sections:
        for fp in sec.footer.paragraphs:
            for r in fp.runs:
                if "[Course Code: Course Name]" in r.text:
                    r.text = r.text.replace("[Course Code: Course Name]", course_label)

    # Cover Page
    _set_paragraph_text_preserve_format(doc.paragraphs[3], "Department of Computer Science")
    _set_paragraph_text_preserve_format(doc.paragraphs[6], COURSE_INFO["project_title_en"], bold=True)
    _set_paragraph_text_preserve_format(doc.paragraphs[8], f"Submitted To (Course Instructor): {COURSE_INFO['instructor_en']}")
    _set_paragraph_text_preserve_format(
        doc.paragraphs[9],
        f"Submitted in Fulfillment of the Course Project Requirements for {course_label}",
    )
    _set_paragraph_text_preserve_format(doc.paragraphs[10], "Submission Date: November 29, 2026")

    # T1: Course banner table
    _set_cell_text_preserve_format(
        doc.tables[1].rows[0].cells[0],
        f"{course_label}\nSemester: First Semester   |   Academic Year: 2026 / 2027   |   Section: {COURSE_INFO['section']}",
        center=True,
        bold=True,
    )

    # T2: 7 Students on Cover Page
    t2 = doc.tables[2]
    _ensure_table_data_rows(t2, len(team))
    for i, m in enumerate(team, start=1):
        row = t2.rows[i]
        _set_cell_text_preserve_format(row.cells[0], m["name_en"])
        _set_cell_text_preserve_format(row.cells[1], m["student_id"], center=True)
        _set_cell_text_preserve_format(row.cells[2], "Computer Science", center=True)

    # Declaration & T3 (7 Students Contribution) + T4 (Evaluation Rubric without brackets)
    _set_paragraph_text_preserve_format(
        doc.paragraphs[13],
        f"We, the undersigned members of Section {COURSE_INFO['section']} Team, hereby declare that this course project report "
        f"and all accompanying Python pipelines, Next.js web application, Neon PostgreSQL database schemas, and deliverables "
        f"constitute our own original work submitted for {course_label}. All UCI datasets, textbooks, and open-source libraries "
        f"have been transparently cited in compliance with Jerash University's Academic Integrity and Plagiarism Policy.",
    )
    t3 = doc.tables[3]
    _ensure_table_data_rows(t3, len(team))
    for i, m in enumerate(team, start=1):
        row = t3.rows[i]
        _set_cell_text_preserve_format(row.cells[0], m["student_id"], center=True)
        _set_cell_text_preserve_format(row.cells[1], m["rep_role_en"])
        _set_cell_text_preserve_format(row.cells[2], f"{m['contrib_pct']}%", center=True)
        _set_cell_text_preserve_format(row.cells[3], "")

    t4 = doc.tables[4]
    for r_i, val in [(1, "20%"), (2, "25%"), (3, "35%"), (4, "20%")]:
        _set_cell_text_preserve_format(t4.rows[r_i].cells[1], val, center=True)

    # English & Arabic Abstracts (P19, P20, P23, P24, P25)
    _set_paragraph_text_preserve_format(
        doc.paragraphs[19],
        f"Educational Data Mining enables universities and schools to detect academically vulnerable students before final exams. "
        f"In this project, we design and deploy a leakage-free Knowledge Discovery in Databases (KDD) pipeline and live decision-support "
        f"web portal on the UCI Student Performance dataset ({integ['math_rows']} Mathematics and {integ['portuguese_rows']} Portuguese records, "
        f"integrated into {integ['integrated_rows']} enrollments with zero missing values). Because {integ['shared_student_pairs']} students appear "
        f"in both subjects, we apply group-aware splitting (GroupShuffleSplit) to achieve zero cross-subject data leakage and implement "
        f"Han et al. Chapters 2, 3, and 4/8 methods directly in Python—including 1.5xIQR outlier diagnostics (54 extreme absence cases), "
        f"Chi-Square testing (prior failures chi2 = {ch34['top_chi_square_attribute']['chi2_stat']:.2f}, p < 0.001), and ID3/C4.5/CART comparison. "
        f"Across five classifiers, Random Forest achieves ROC-AUC = {best_a['roc_auc']:.4f} in Scenario A (Early Warning without G1/G2) and "
        f"ROC-AUC = {best_b['roc_auc']:.4f} (Accuracy = {best_b['accuracy']*100:.2f}%) in Scenario B (Mid-Semester), while Random Forest Regression "
        f"predicts final grade G3 with MAE = {best_rb['mae']:.4f} and R² = {best_rb['r2']:.4f}, supported by 4 K-Means personas, 14 Apriori rules, "
        f"and a cloud deployment on Vercel with Neon PostgreSQL.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[20],
        "Keywords: Educational Data Mining, Student Performance Prediction, Group-Aware Cross-Validation, Random Forest, K-Means, Apriori.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[23],
        f"يمكّن تنقيب البيانات التعليمية المؤسسات الأكاديمية من اكتشاف الطلبة المعرضين للتعثر مبكراً قبل الامتحانات النهائية. "
        f"يقدم هذا المشروع منظومة متكاملة لاكتشاف المعرفة (KDD) على بيانات أداء الطلبة من UCI (395 سجلاً للرياضيات و649 للبرتغالية بمجموع {integ['integrated_rows']} سجلاً دون قيم مفقودة). "
        f"ولمعالجة وجود {integ['shared_student_pairs']} طالباً مشتركاً بين المادتين، تم تطبيق التقسيم المعتمد على المجموعة لمنع تسرب البيانات بنسبة 0%، وإسقاط نظريات كتاب المساق (Han et al.) "
        f"في الفصول 2 و3 و4 عملياً بما يشمل قاعدة 1.5×IQR للقيم الشاذة (54 حالة غياب) واختبار Chi-Square ومقارنة ID3 وC4.5 وCART. "
        f"أظهرت النتائج تفوق خوارزمية Random Forest بمساحة تحت المنحنى ROC-AUC بلغت {best_a['roc_auc']:.2f} للإنذار المبكر و{best_b['roc_auc']:.2f} (دقة {best_b['accuracy']*100:.1f}%) بمنتصف الفصل، "
        f"وبخطأ انحدار أقل من علامة واحدة (MAE = {best_rb['mae']:.2f} من 20)، مدعوماً بـ 4 مجموعات K-Means و14 قاعدة Apriori وتطبيق ويب حي على Vercel وقاعدة Neon.",
        rtl=True,
    )
    _set_paragraph_text_preserve_format(doc.paragraphs[24], "", rtl=True)
    _set_paragraph_text_preserve_format(
        doc.paragraphs[25],
        "الكلمات المفتاحية: تنقيب البيانات التعليمية، التنبؤ بأداء الطلبة، منع تسرب البيانات، الغابات العشوائية، العنقدة، قواعد الارتباط.",
        rtl=True,
    )

    # TOC Note & Front Matter Lists
    _set_paragraph_text_preserve_format(
        doc.paragraphs[28],
        "Table of Contents follows Chapters 1–5 and Appendices A–B below (right-click in Microsoft Word and choose 'Update Field' to generate page numbers).",
    )

    abbr_rows = [
        ("API", "Application Programming Interface"),
        ("AUC / ROC", "Area Under the Receiver Operating Characteristic Curve"),
        ("CART", "Classification and Regression Trees (Gini Index)"),
        ("CV", "Group-Aware Cross-Validation (5-Fold GroupKFold)"),
        ("EDA", "Exploratory Data Analysis"),
        ("EDM", "Educational Data Mining"),
        ("IQR", "Interquartile Range (Tukey 1.5xIQR Outlier Rule)"),
        ("KDD", "Knowledge Discovery in Databases"),
        ("MAE / RMSE", "Mean Absolute Error / Root Mean Squared Error"),
        ("UCI", "University of California, Irvine Machine Learning Repository"),
    ]
    t7 = doc.tables[7]
    _ensure_table_data_rows(t7, len(abbr_rows))
    for i, (abbr, full) in enumerate(abbr_rows, start=1):
        _set_cell_text_preserve_format(t7.rows[i].cells[0], abbr, bold=True)
        _set_cell_text_preserve_format(t7.rows[i].cells[1], full)

    _set_paragraph_text_preserve_format(
        doc.paragraphs[32],
        "Figure 3.1: Five-Number Summary Boxplots & 1.5xIQR Outlier Fence on Absences ........................... Ch. 3\n"
        "Figure 4.1: Dual-Scenario Classification Comparison (ROC-AUC & At-Risk F1) ............................ Ch. 4\n"
        "Figure 4.2: Holdout ROC Curves Across All Five Classifiers (Scenarios A & B) .......................... Ch. 4\n"
        "Figure 4.3: G3 Grade Regression RMSE Comparison & Residual Diagnostics ................................ Ch. 4\n"
        "Figure 4.4: K-Means Elbow / Silhouette Selection & 2D PCA Student Personas ............................ Ch. 4",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[34],
        "Table 1.1: Mapping of Data Mining Course Concepts (Ch. 1–4) to Implementation .......................... Ch. 1\n"
        "Table 2.1: Comparative Analysis of Related Educational Data Mining Approaches ......................... Ch. 2\n"
        "Table 4.1: Development Environment and Production Technology Stack .................................... Ch. 4\n"
        "Table 4.2: Automated Unittest & Functional Verification Log (10/10 Passed) ............................ Ch. 4",
    )

    # Chapter 1
    _set_paragraph_text_preserve_format(
        doc.paragraphs[39],
        f"This project builds an end-to-end Educational Data Mining (EDM) platform to predict secondary student academic outcomes "
        f"(pass threshold G3 >= 10 out of 20) and flag at-risk learners early. By combining the UCI Mathematics ({integ['math_rows']} rows) "
        f"and Portuguese ({integ['portuguese_rows']} rows) datasets into {integ['integrated_rows']} records and deploying a cloud-hosted "
        f"4-tab dashboard ({LIVE_URL}), advisors gain both semester-start warnings and high-accuracy mid-semester forecasts.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[41],
        f"(1) Existing gap: Roughly {integ['fail_rate_pct']}% of student course enrollments end in failure (230 out of 1,044), yet schools "
        f"react only after final exams, and naive ML scripts leak identity across {integ['shared_student_pairs']} students enrolled in both subjects. "
        f"(2) Significance: Early detection enables timely tutoring and attendance alerts before cumulative academic gaps form. "
        f"(3) Solution: A leakage-free Dual-Scenario pipeline separating Day-1 features (Scenario A) from mid-semester grades G1/G2 (Scenario B).",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[43],
        "All core theoretical foundations covered in Data Mining (10014412611) using Han, Kamber & Pei (3rd ed.) are directly "
        "implemented and verified inside modular Python code and automated unit tests, as summarized in Table 1.1:",
    )
    t10_rows = [
        ("Ch. 1: 8-Step KDD Process", "End-to-end pipeline from UCI acquisition to live Vercel + Neon deployment."),
        ("Ch. 2: Attribute Types, 5-Number & Dissimilarity", "33-attribute taxonomy, 1.5xIQR (54 absences outliers), and Mixed-Type Dissimilarity matrix."),
        ("Ch. 3: Data Preprocessing & Chi-Square", f"Entity matching (370 shared students), Chi2 test (top={ch34['top_chi_square_attribute']['attribute']} 142.05), Min-Max/Z-Score/Decimal Scaling & Binning."),
        ("Ch. 4/8: Classification, ID3/C4.5/CART & Rules", "5 classifiers, ID3 Gain vs C4.5 GainRatio & CART Gini proof, 7 IF-THEN rules, ROC-AUC, Sensitivity & Specificity."),
        ("Ch. 8/9: Regression & Descriptive Mining", "5 G3 regressors (MAE = 0.9015, R2 = 0.8245), K-Means personas (k=4), and 14 Apriori risk rules."),
    ]
    t10 = doc.tables[10]
    _ensure_table_data_rows(t10, len(t10_rows))
    for i, (concept, app) in enumerate(t10_rows, start=1):
        _set_cell_text_preserve_format(t10.rows[i].cells[0], concept, bold=True)
        _set_cell_text_preserve_format(t10.rows[i].cells[1], app)

    _set_paragraph_text_preserve_format(
        doc.paragraphs[45],
        "The project pursues four verifiable technical and academic objectives across the full semester:",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[46],
        f"Objective 1: Integrate Math and Portuguese UCI files cleanly ({integ['integrated_rows']} rows, 0 missing) while enforcing 0% train/test overlap across the {integ['shared_student_pairs']} shared students.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[47],
        "Objective 2: Benchmark 5 binary/3-tier classifiers and 5 regressors across Dual Scenarios (Early Warning vs Mid-Semester) using 5-Fold Group Cross-Validation.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[48],
        f"Objective 3: Implement Han et al. Ch. 2–4 formulas in tested Python code (10/10 unittest pass), uncover K-Means/Apriori insights, and deploy a public Next.js + Neon web portal ({LIVE_URL}).",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[50],
        "In-Scope: Leakage-free KDD Python pipeline, 14 publication figures (300 DPI), Dual-Scenario predictor APIs, Neon PostgreSQL prediction logging, batch CSV screening, and local Streamlit backup. "
        "Out-of-Scope: Direct live integration with external Ministry/SIS registrar servers and real-time classroom attendance hardware.",
    )

    # Chapter 2
    _set_paragraph_text_preserve_format(
        doc.paragraphs[55],
        "Cortez and Silva (2008) introduced the UCI Portuguese secondary-school dataset (395 Math, 649 Portuguese enrollments across 33 attributes) "
        "and demonstrated that G1 and G2 period grades dominate G3 accuracy, whereas excluding prior grades exposes socio-behavioral risk drivers "
        "(prior failures, absences, study time, higher-education aspiration). Han, Kamber & Pei (2011) provide the mathematical foundations applied here: "
        "Mixed-Type Dissimilarity d(i,j), Tukey 1.5xIQR fences, Chi-Square contingency testing chi2 = sum((O-E)^2 / E), Shannon Entropy Info(D), C4.5 GainRatio = Gain/SplitInfo, "
        "and CART Gini reduction.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[57],
        "Table 2.1 contrasts standard manual advising and Cortez & Silva's original single-subject benchmarks with our integrated Dual-Scenario EDM web system:",
    )
    t13_rows = [
        ("Cortez & Silva (2008) Benchmark", "Separate offline models for Math and Portuguese", "Established baseline accuracy with and without G1/G2", "No cross-subject group isolation, no K-Means/Apriori, no live web UI"),
        ("Manual Advisor Grade Review", "End-of-term inspection of raw G1/G2 sheets", "Simple human judgment for small classes", "Reactive (too late for early support), unscalable for large cohorts"),
        ("Proposed Dual-Scenario EDM Portal", "Group-isolated Dual-Scenario ML + Ch.2–4 theory + K-Means/Apriori + Web API", "0% leakage, Day-1 alerts (AUC 0.79), Mid-Sem accuracy 90.7%, live CSV + Neon DB", "Bounded to 1,044 UCI student records for training"),
    ]
    t13 = doc.tables[13]
    _ensure_table_data_rows(t13, len(t13_rows))
    for i, rvals in enumerate(t13_rows, start=1):
        for c_i, val in enumerate(rvals):
            _set_cell_text_preserve_format(t13.rows[i].cells[c_i], val, bold=(c_i == 0))

    # Chapter 3
    _set_paragraph_text_preserve_format(
        doc.paragraphs[63],
        "FR-01 (Interactive Overview & EDA): Display cohort KPIs (1,044 rows, 78% pass rate), attribute taxonomy, and Math vs Portuguese distributions.\n"
        "FR-02 (Single-Student Risk Predictor): Accept student attributes, toggle Scenario A (Early) or B (Mid-Semester), predict G3 (0–20) + Risk Tier, and log runs to Neon PostgreSQL.\n"
        "FR-03 (Data Quality, Personas & Rules): Present 1.5xIQR outlier diagnostics (54 absence cases), 4 K-Means student personas, and 14 Apriori rules.\n"
        "FR-04 (Model Benchmarking & Batch CSV Screener): Compare all models and score entire class CSV files (including 1-click Sample CSV template).",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[65],
        "NFR-01 (Zero Data Leakage): GroupShuffleSplit and 5-Fold GroupKFold guarantee 0 overlapping student entities between train (830 rows) and test (214 rows).\n"
        "NFR-02 (Responsiveness): Serverless Next.js Route Handlers compute predictions from exported model weights in <50 ms without cold-start delays.\n"
        "NFR-03 (Reproducibility & Verification): All metrics, tables, and 10 automated unit tests (matching textbook slide examples within 0.002) run deterministically with random_state=42.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[67],
        "The end-to-end architecture follows an 8-stage KDD workflow: (1) UCI CSV ingestion -> (2) Canonical 13-key student matching (370 shared pairs) -> "
        "(3) Ch. 2–3 statistical & outlier diagnostics -> (4) Leakage-free Pipeline preprocessing (SimpleImputer, StandardScaler, OneHotEncoder inside fit folds) -> "
        "(5) Dual-Scenario supervised training + Ch. 4 ID3/C4.5/CART rules -> (6) K-Means & Apriori descriptive mining -> (7) Export compact JSON bundle -> "
        "(8) Cloud deployment on Vercel Next.js API + Neon PostgreSQL.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[70],
        "Supervised learning benchmarks 5 classifiers (Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, MLP with balanced class weights) "
        "and 5 regressors (Ridge, Decision Tree, Random Forest, Gradient Boosting, SVR). Attribute selection diagnostics prove Ch. 4 textbook theory: "
        f"ID3 Information Gain favors multivalued failures_level (Gain = {ch34['id3_root_attribute']['gain_id3']:.4f}), while C4.5 Gain Ratio penalizes SplitInfo "
        f"and picks has_prior_failures (GainRatio = {ch34['c45_root_attribute']['gain_ratio_c45']:.4f}) alongside CART (delta Gini = {ch34['cart_root_attribute']['delta_gini_cart']:.4f}).",
    )
    p72_ref = doc.paragraphs[72]
    _set_paragraph_text_preserve_format(
        p72_ref,
        f"Schema & Feature Design: Integrated dataset contains 1,044 rows x 34 base fields + `student_group_id` + engineered behavioral ratios "
        f"(`parent_edu_avg`, `alcohol_avg`, `has_prior_failures`, `high_absences`, `support_count`, `study_to_goout_ratio`), strictly excluding G1/G2/avg_prior_grade in Scenario A. "
        f"Chi-Square confirmed strong failure association for `has_prior_failures` (chi2 = 142.05, p < 0.001), `higher` (49.81), and `subject` (43.79). "
        f"In Neon PostgreSQL, table `prediction_logs` persists timestamp, scenario, subject, key inputs, predicted G3, risk probability, and risk tier. "
        f"Figure 3.1 illustrates the Five-Number Summary and Tukey 1.5xIQR outlier threshold (15 absences) retained as genuine dropout signals.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[74],
        f"The production UI ({LIVE_URL}) organizes analytics into four sequential tabs aligned with user roles: "
        "(Tab 1: Overview) cohort KPIs and interactive Recharts grade distributions; "
        "(Tab 2: Predict Student) single-student calculator with 3 quick presets (At-Risk, Borderline, Strong), scenario switch, and Neon history log; "
        "(Tab 3: Insights & Personas) 1.5xIQR outliers, 4 K-Means personas, and 14 Apriori risk rules; and "
        "(Tab 4: Models & Batch Check) algorithm benchmarks plus Sample CSV template download and bulk CSV screening.",
    )

    # Chapter 4
    stack_rows = [
        ("Core Data Mining Language", "Python 3.15", "Data integration, Ch. 2–4 formulas, modeling & report generation"),
        ("ML & Statistical Libraries", "scikit-learn, pandas, scipy, joblib", "Pipelines, 5-Fold Group CV, Chi-Square, K-Means & Apriori"),
        ("Web Frontend & Charts", "Next.js 15, React 19, Tailwind, Recharts", "4-tab responsive portal & interactive browser visualizations"),
        ("Serverless API & Database", "Vercel Route Handlers + Neon PostgreSQL", "Real-time prediction endpoints & persistent prediction_logs table"),
        ("Local Backup & Verification", "Streamlit + unittest", "Offline demo UI (port 8501) & 10/10 automated equation/pipeline tests"),
    ]
    t18 = doc.tables[18]
    _ensure_table_data_rows(t18, len(stack_rows))
    for i, rvals in enumerate(stack_rows, start=1):
        for c_i, val in enumerate(rvals):
            _set_cell_text_preserve_format(t18.rows[i].cells[c_i], val, bold=(c_i == 0))

    p80_ref = doc.paragraphs[80]
    _set_paragraph_text_preserve_format(
        p80_ref,
        f"Experimental execution across the leakage-free holdout set (n=214) confirms strong predictive performance. "
        f"In Scenario A (Early Warning), {best_a['model']} achieves ROC-AUC = {best_a['roc_auc']:.4f} (Accuracy = {best_a['accuracy']*100:.2f}%, "
        f"Sensitivity = {ext_a['sensitivity_tpr']:.4f}, Specificity = {ext_a['specificity_tnr']:.4f}). In Scenario B (Mid-Semester), "
        f"{best_b['model']} improves to ROC-AUC = {best_b['roc_auc']:.4f} (Accuracy = {best_b['accuracy']*100:.2f}%, F1 = {best_b['f1_at_risk']:.4f}, "
        f"Sensitivity = {ext_b['sensitivity_tpr']:.4f}, Specificity = {ext_b['specificity_tnr']:.4f}, Error Rate = {ext_b['test_error_rate']:.4f}, "
        f"Train-Test gap = {ext_b['train_test_gap']:.4f}). For continuous G3 regression, {best_rb['model']} achieves MAE = {best_rb['mae']:.4f} "
        f"(< 1 point on a 20-point scale), RMSE = {best_rb['rmse']:.4f}, and R² = {best_rb['r2']:.4f}. "
        f"Unsupervised K-Means (k=4) isolates Persona 4 (High-Risk Chronic Failure: 97 enrollments, mean G3 = 6.02, fail rate = 77.32%), "
        f"while Apriori extracts 14 rules (top lift = 2.84 for failures>=1 AND subject=Math => Fail).",
    )

    _set_paragraph_text_preserve_format(
        doc.paragraphs[82],
        "All core KDD invariants, exact Ch. 2–4 textbook formulas, model outputs, and live deployment configurations were verified via our automated "
        "unittest suite (Ran 10 tests in 2.860s — OK), summarized in Table 4.2:",
    )
    test_rows = [
        ("TC-01", "Dataset Shapes & Missingness", "Raw Math (395) + Por (649)", "1,044 integrated rows, 0 NaNs, >=370 pairs", "Pass"),
        ("TC-02", "Zero Group Data Leakage", "GroupShuffleSplit(test_size=0.20)", "0 overlapping student_group_id across train/test", "Pass"),
        ("TC-03", "Scenario A Grade Exclusion", "engineer_features(include_midterm=False)", "G1, G2, G3, avg_prior_grade strictly absent", "Pass"),
        ("TC-04", "Ch. 2 Mixed Dissimilarity Formula", "Exact textbook 3-row mixed example", "Computed d(0,1) matches hand calculation 0.625", "Pass"),
        ("TC-05", "Ch. 3 Chi-Square & Normalization", "Slide 17 (1,500 table) & Slide 27 values", "chi2=507.94 (df=1), Min-Max/Z/Decimal exact", "Pass"),
        ("TC-06", "Ch. 4 ID3, C4.5 & CART Measures", "Play Golf (14 rows) & buys_computer Gini", "Gain=0.247, GainRatio=0.156, Gini_A=0.443", "Pass"),
        ("TC-07", "Ch. 4 Rule Assessment & Outputs", "Slide 39 rule (5/14 covers, 3/5 correct)", "Coverage=0.357, Accuracy=0.60 & 7 metric files OK", "Pass"),
        ("TC-08", "Saved Models Inference", "Holdout sample batch prediction", "Valid probabilities [0,1] & bounded G3 forecasts", "Pass"),
    ]
    t19 = doc.tables[19]
    _ensure_table_data_rows(t19, len(test_rows))
    for i, rvals in enumerate(test_rows, start=1):
        for c_i, val in enumerate(rvals):
            _set_cell_text_preserve_format(t19.rows[i].cells[c_i], val, center=(c_i in (0, 4)), bold=(c_i in (0, 4)))

    # Chapter 5
    _set_paragraph_text_preserve_format(
        doc.paragraphs[86],
        f"This project delivered an accurate, interpretable, and leakage-free Student Performance Prediction system grounded in Data Mining theory. "
        f"By separating Scenario A ({best_a['model']} AUC={best_a['roc_auc']:.3f}) from Scenario B ({best_b['model']} AUC={best_b['roc_auc']:.3f}, "
        f"Regression R²={best_rb['r2']:.3f}, MAE={best_rb['mae']:.2f}) and enforcing strict identity isolation across 1,044 enrollments, "
        f"instructors receive actionable early alerts alongside K-Means student personas and Apriori rules in a live Vercel + Neon web portal.",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[88],
        "Future extensions include (1) integrating weekly LMS assignment and attendance streams (e.g., Moodle/DUUSU event logs) for dynamic risk updates; "
        "(2) adding per-student local SHAP feature-attribution plots inside Tab 2; and (3) validating cross-semester generalization on university GPA datasets.",
    )

    # References (after P89)
    _set_paragraph_text_preserve_format(
        doc.paragraphs[90],
        "[1] J. Han, M. Kamber, and J. Pei, Data Mining: Concepts and Techniques, 3rd ed. Waltham, MA, USA: Morgan Kaufmann, 2011.\n"
        "[2] P. Cortez and A. M. G. Silva, 'Using data mining to predict secondary school student performance,' in Proc. 5th FUBUTEC, 2008, pp. 5–12.\n"
        "[3] C. Romero and S. Ventura, 'Educational data mining and learning analytics: An updated survey,' WIREs Data Mining Knowl. Discov., vol. 10, no. 3, p. e1355, 2020.\n"
        "[4] F. Pedregosa et al., 'Scikit-learn: Machine learning in Python,' J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.\n"
        f"[5] Live Project Portal & Deployment, 'Student Academic Performance Prediction App.' {LIVE_URL} (accessed Nov. 29, 2026).",
    )
    _set_paragraph_text_preserve_format(doc.paragraphs[91], "")

    # Appendix A & B
    _set_paragraph_text_preserve_format(
        doc.paragraphs[94],
        "# 04_src/preprocessing.py — Group-Aware Split (Zero Cross-Subject Leakage)\n"
        "splitter = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)\n"
        "train_idx, test_idx = next(splitter.split(df, df['at_risk'], groups=df['student_group_id']))\n"
        "assert set(df.iloc[train_idx]['student_group_id']).isdisjoint(set(df.iloc[test_idx]['student_group_id']))\n\n"
        "# 04_src/ch03_ch04_theory.py — C4.5 Gain Ratio (Ch. 4 Slides 32-33)\n"
        "def compute_gain_ratio(series, y):\n"
        "    _, _, gain = compute_information_gain(series, y)\n"
        "    split_info = compute_entropy(np.asarray(series.astype(str)))\n"
        "    return gain, split_info, (gain / split_info if split_info > 0 else 0.0)",
    )
    _set_paragraph_text_preserve_format(
        doc.paragraphs[96],
        f"1. Live Cloud Access (Recommended): Open {LIVE_URL} in any modern browser to test Tabs 1–4 (Overview, Predict Student with Neon DB logging, Insights/Outliers/Personas, and Models/Batch CSV).\n"
        "2. Reproduce Full KDD Pipeline & Tests: Run `\\.venv\\Scripts\\python.exe 04_src\\run_pipeline.py` followed by `\\.venv\\Scripts\\python.exe -m unittest 04_src\\test_theory_and_pipeline.py -v` (10/10 pass).\n"
        "3. Run Local Next.js Web App: `cd frontend && npm install && npm run dev`, then open `http://localhost:3000`.\n"
        "4. Run Offline Streamlit Backup: `\\.venv\\Scripts\\python.exe -m streamlit run 06_app\\app.py`, then open `http://localhost:8501`.",
    )

    # Collect all 7 template instruction/callout boxes BEFORE removing to avoid index shifting
    to_remove = [doc.tables[box_idx]._element for box_idx in (5, 6, 9, 12, 15, 17, 21)]
    for tbl_el in to_remove:
        tbl_el.getparent().remove(tbl_el)

    # Insert figures after filling all indexed text paragraphs so paragraph indices never shift
    _insert_picture_after(
        p72_ref,
        "02_five_number_boxplots_outliers.png",
        "Figure 3.1: Five-Number Summary Boxplots and Tukey 1.5xIQR Outlier Fence (54 extreme absence records retained).",
        width_in=5.8,
    )
    for img_name, cap in [
        ("12_kmeans_elbow_silhouette_personas.png", "Figure 4.4: K-Means Elbow / Silhouette Selection (k=4) & 2D PCA Student Personas."),
        ("10_regression_comparison_and_residuals.png", "Figure 4.3: Final Grade (G3) Regression Comparison & Residual Diagnostics."),
        ("08_roc_curves_dual_scenario.png", "Figure 4.2: Holdout Test ROC Curves Across All Five Classifiers (Scenarios A & B)."),
        ("07_classification_model_comparison.png", "Figure 4.1: Dual-Scenario Binary Classification Comparison (ROC-AUC & At-Risk F1)."),
    ]:
        _insert_picture_after(p80_ref, img_name, cap, width_in=5.8)

    REPORT_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(REPORT_OUTPUT))
    return REPORT_OUTPUT


if __name__ == "__main__":
    p_m1 = fill_m1_pbl_proposal()
    p_rep = fill_jerash_final_report()
    print(f"Saved filled M1 PBL Proposal:    {p_m1} ({p_m1.stat().st_size} bytes)")
    print(f"Saved filled Jerash Final Report:{p_rep} ({p_rep.stat().st_size} bytes)")
