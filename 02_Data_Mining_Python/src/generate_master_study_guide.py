"""Generate the Arabic RTL Master Study Guide and standalone 1-page Glossary (.docx) for all 7 members."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Tuple

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import COURSE_INFO
from generate_team_cards_docx import (
    CARDS,
    LIVE_DEMO_URL,
    NAVY_HEX,
    OUT_DIR,
    SCRIPT_BG_HEX,
    SOFT_BG_HEX,
    TEAL_HEX,
    _add_banner,
    _add_rtl_run,
    _configure_doc,
    _set_cell_bg,
    _set_cell_margins,
    _set_rtl_para,
)

MASTER_FILENAME = "00_الملخص_الشامل_للمشروع_للدراسة_لكل_الفريق.docx"
GLOSSARY_FILENAME = "00b_قاموس_المصطلحات_المبسط_صفحة_واحدة.docx"

# 1-page easy Arabic glossary (under 1 line per term, rounded numbers, zero code jargon)
GLOSSARY_ROWS: List[Tuple[str, str]] = [
    ("بيانات UCI + Cortez & Silva", "بيانات حقيقية لـ 1,044 سجل طالب (395 رياضيات + 649 برتغالية)، فيها 33 معلومة و0 قيم مفقودة."),
    ("Nominal / Binary / Ordinal / Numeric", "أنواع البيانات في Ch.2: أسماء وفئات (مثل الوظيفة)، نعم/لا (مثل الدعم)، درجات مرتبة (1–5)، وأرقام فعلية (الغياب والعلامة)."),
    ("EDA (التحليل الاستكشافي)", "رسم وفهم البيانات قبل بناء النماذج؛ كشف أن النجاح الكلي ~78% (الرياضيات ~67% أصعب من البرتغالية ~85%)."),
    ("Scenario A vs Scenario B", "نموذجان: الأول مبكر قبل الامتحانات بدون G1 وG2 للإنذار المبكر، والثاني بمنتصف الفصل مع G1 وG2 لدقة أعلى."),
    ("Classification vs Regression", "التصنيف يحدد الفئة (ناجح أو معرض للخطر)، بينما الانحدار يتوقع العلامة الرقمية بالضبط من 0 إلى 20."),
    ("ROC-AUC (0 إلى 1)", "مقياس قوة تمييز النموذج بين الناجح والراسب: ~0.79 ممتازة بداية الفصل، و ~0.98 (دقة ~91%) بمنتصف الفصل."),
    ("Class Balancing (موازنة الفئات)", "طريقة لمنع النموذج من إهمال الراسبين لأن نسبتهم ~22% فقط مقابل ~78% ناجحين."),
    ("Data Leakage + Group Split", "مشكلة ظهور نفس الطالب (من الـ 370 المشتركين) في التدريب والاختبار؛ حللناها بعزل هوية الطالب (0 تداخل)."),
    ("Outliers (قاعدة 1.5×IQR)", "طريقة كشف القيم الشاذة؛ وجدنا 54 حالة غياب فوق 15 يوماً وأبقيناها لأنها إشارة خطر حقيقية وليست خطأً."),
    ("K-Means (k = 4) & Apriori", "تعلّم غير موجّه: K-Means قسّم الطلبة لـ 4 مجموعات (مجموعة الخطر رسوبها ~77%)، وApriori استخرج 14 قاعدة إنذار."),
    ("MAE & R² (في الانحدار)", "MAE = ~0.90 تعني أن توقع العلامة يبتعد أقل من علامة واحدة من 20؛ وR² ≈ 0.83 يعني تفسير 83% من تباين الدرجات."),
    ("Chi-Square & Normalization (Ch.3)", "اختبار Chi-Square أثبت أن الرسوب السابق أهم عامل مرتبط بالفشل، والتطبيع يوحد مقياس الأرقام (مثل الغياب)."),
    ("ID3 / C4.5 / CART & Specificity (Ch.4)", "3 طرق لاختيار أهم سؤال بأول الشجرة (والإجابة: هل لديه رسوب سابق؟)، وSpecificity تقيس دقة تمييز الناجحين (~80% مبكراً، ~90% نصفياً)."),
]

GOLDEN_NUMBERS: List[Tuple[str, str]] = [
    ("حجم البيانات الكلي", "1,044 سجل (395 رياضيات + 649 برتغالية)، 33 خاصية أصلية، و 0 قيم مفقودة."),
    ("الطلبة الفريدون والمشتركون", "674 طالباً فريداً، منهم 370 طالباً مشتركاً بين المادتين (0 تداخل بين التدريب والاختبار)."),
    ("نسبة النجاح والرسوب", "النجاح = G3 ≥ 10 من 20. النجاح الكلي ~78% مقابل ~22% معرض للخطر (الرياضيات ~67% والبرتغالية ~85%)."),
    ("القيم الشاذة (1.5×IQR)", "54 حالة غياب متطرفة (فوق 15 يوماً)؛ احتفظنا بها عمداً لأنها إشارة خطر حقيقية وليست خطأ إدخال."),
    ("نماذج التصنيف (Random Forest)", "المبكر بدون G1/G2: تمييز AUC ≈ 0.79 (دقة ~76%). بمنتصف الفصل مع G1/G2: تمييز AUC ≈ 0.98 (دقة ~91%)."),
    ("نماذج الانحدار (توقع G3)", "المبكر: RMSE ≈ 3.05. بمنتصف الفصل: Random Forest يخطئ بأقل من علامة واحدة (MAE ≈ 0.90 من 20، R² ≈ 0.83)."),
    ("العنقدة (K-Means, k = 4)", "أربع مجموعات طلابية: المتفوقون (~34%، رسوب ~10%)، المتوسطون (~39%، ~18%)، المشتتون (~18%، ~26%)، ومجموعة الخطر (~9%، رسوب ~77%)."),
    ("قواعد الارتباط (Apriori)", "14 قاعدة؛ أقوى قاعدة: وجود رسوب سابق + مادة الرياضيات يرفع خطر الرسوب نحو ~2.8 ضعف."),
    ("الاختبارات البرمجية الآلية", "10 اختبارات وحدة آلية (unittest) ناجحة 10/10 — المسؤول عن شرح الكود والباك إند: عمر (232414) وحده."),
    ("التطبيق الحي وقاعدة البيانات", f"موقع ويب حي على Vercel ({LIVE_DEMO_URL}) مربوط بقاعدة Neon PostgreSQL مع نسخة محلية احتياطية."),
]

# Exact sequential flow matching Website Tabs 1 -> 2 -> 3 -> 4 (and zero .py filenames on members 2-7)
KDD_JOURNEY_ROWS: List[Tuple[str, str, str, str]] = [
    (
        "الدور 1: الافتتاح والكود والباك إند",
        "Python + Next.js + Vercel + Neon PostgreSQL + 10/10 اختبارات آلية وفصل G1/G2 (فكرة المشروع والـ Live Demo)",
        "الموقع بالكامل (Tabs 1–4) + المرجع الوحيد للكود",
        "عمر ابراهيم العتوم (232414) — Slide 1-2",
    ),
    (
        "الدور 2: البيانات وتصنيف الخصائص",
        "بيانات UCI (1,044 سجل، 0 مفقود) + تصنيف Ch.2 إلى Nominal/Binary/Ordinal/Numeric (لم نحتج لمعالجة قيم مفقودة)",
        "Tab 1 (Overview) — البطاقات الإحصائية العليا",
        "علي حسن عتوم (242038) — Slide 3-4",
    ),
    (
        "الدور 3: التحليل الاستكشافي EDA",
        "رسومات التوزيع ومقارنة الرياضيات (~67%) بالبرتغالية (~85%) والارتباط لاكتشاف أهم أسباب الرسوب قبل النمذجة",
        "Tab 1 (Overview) — الرسوم التفاعلية للدرجات",
        "عباده عبدالله الراعوش (230762) — Slide 5-6",
    ),
    (
        "الدور 4: التصنيف والتنبؤ الفردي",
        "5 مصنفات تفوقت فيها Random Forest + موازنة الفئات (~22% راسبون) + ROC-AUC (0.79 مبكراً، 0.98 نصفياً)",
        "Tab 2 (Predict Student) — التنبؤ الفردي والتوصيات",
        "عرفه نمر حلاوه (221780) — Slide 7-8",
    ),
    (
        "الدور 5: الدمج ومنع التسرب والشذوذ",
        "دمج المادتين + Group Splitting لمنع تسرب 370 طالباً (بدل العشوائي) + قاعدة 1.5×IQR لكشف 54 غياباً شاذة (Ch.2 & Ch.3)",
        "Tab 3 (Insights) — القيم الشاذة وجودة البيانات",
        "زيد عبدالكريم الحراحشه (230165) — Slide 9-10",
    ),
    (
        "الدور 6: المجموعات وقواعد الخطر",
        "تعلّم غير موجّه: عنقدة K-Means إلى 4 مجموعات + خوارزمية Apriori لاستخراج 14 قاعدة للإنذار السريع",
        "Tab 3 (Insights) — الشخصيات الـ 4 وقواعد Apriori",
        "كريم فوزي زريقات (231583) — Slide 11-12",
    ),
    (
        "الدور 7: الانحدار ومقارنة CSV والختام",
        "5 نماذج انحدار (Random Forest بـ MAE < 1 علامة و R² ≈ 0.83) + Cross-Validation + فحص صف كامل بـ CSV + QR",
        "Tab 4 (Models & Batch) — المقارنة وCSV + QR",
        "شرحبيل جمال علوان (231770) — Slide 13-14",
    ),
]

PROJECT_COMPONENTS: List[Tuple[str, str]] = [
    ("01_proposal/ و 02_progress_report/", "مقترح المشروع الرسمي (النموذج الأول) وتقرير التقدم المرحلي للأسبوع الثامن."),
    ("03_data/", "بيانات UCI الأصلية والبيانات المدمجة النظيفة مع جداول القيم الشاذة وتصنيف الخصائص."),
    ("04_src/ و 05_notebooks/", "كود Python المنظّم والاختبارات الآلية (10/10) + الدفتر التفاعلي المنفذ — يشرحها عمر (232414) وحده عند سؤال الدكتور."),
    ("frontend/ و backend/ و 06_app/", "موقع الويب الحي (Next.js + Neon على Vercel) + نسخة Python/FastAPI + تطبيق Streamlit المحلي الاحتياطي."),
    ("07_outputs/", "14 رسماً بيانياً بدقة 300 DPI + صورة QR للموقع + النماذج المحفوظة وجداول النتائج."),
    ("08_final_report/", "التقرير النهائي الكامل من 8 فصول متطابق مع هيكل الدكتور ومحدّث بنظريات Ch.2 و Ch.3 و Ch.4."),
    ("09_presentation/", "العرض التقديمي (14 شريحة متسلسلة مع الموقع) + بطاقات Word للأعضاء + القاموس المبسط + هذا الملخص الشامل."),
]

COMPREHENSIVE_QAS: List[Tuple[str, str]] = [
    (
        "ما هي فكرة المشروع باختصار وما هي مخرجاته؟",
        "نظام ذكي للتنبؤ بأداء طلبة المدارس واكتشاف المعرضين للرسوب مبكراً على بيانات UCI (1,044 سجلاً)، يقدّم تصنيفاً ثنائياً (ناجح/معرض للخطر)، تصنيفاً ثلاثي المستويات، وتوقع العلامة النهائية G3 من 20، مع موقع ويب حي وتوصيات للمرشد.",
    ),
    (
        "لماذا قسّمتم النمذجة إلى Scenario A و Scenario B؟",
        "لأن علامات الفترتين G1 و G2 تعطي دقة عالية (~98%) لكنها تكشف الطالب متأخراً. لذلك بنينا Scenario A (إنذار مبكر بدون G1/G2 من بداية الفصل بتمييز ~0.79)، و Scenario B (مع G1/G2 لمتابعة منتصف الفصل).",
    ),
    (
        "كيف دمجتم ملف الرياضيات (395) والبرتغالية (649) دون مشاكل؟",
        "جمعناهما في 1,044 سجلاً مع تمييز اسم المادة، واكتشفنا وجود 370 طالباً مشتركاً مسجلين في المادتين معاً باستخدام الخصائص الـ 13 الديموغرافية.",
    ),
    (
        "ماذا يعني Data Leakage وكيف منعتموه؟",
        "يعني ظهور الطالب نفسه في التدريب والاختبار معاً مما يعطي دقة وهمية. منعناه بعزل هوية الطالب عبر Group Splitting ليصبح التداخل بين التدريب والاختبار 0 طالباً.",
    ),
    (
        "هل توجد قيم مفقودة في البيانات؟ وماذا عن القيم الشاذة (Outliers)؟",
        "لا توجد أي قيم مفقودة (0 مفقود). أما القيم الشاذة فكشفنا بقاعدة 1.5×IQR وجود 54 حالة غياب فوق 15 يوماً، ولم نحذفها لأن الطالب كثير الغياب هو فعلاً الأكثر عرضة للرسوب.",
    ),
    (
        "كيف طبّقتم نظريات Chapter 2 من الكتاب؟",
        "صنفنا الـ 33 خاصية إلى Nominal و Binary و Ordinal و Numeric، وحسبنا ملخص الأرقام الخمسة وقاعدة IQR، ومعادلة التشابه للبيانات المختلطة لمقارنة الطلبة.",
    ),
    (
        "ما هي أبرز العوامل الإضافية (Feature Engineering) التي أضفتموها؟",
        "أضفنا مؤشرات تعليمية مفهومة مثل متوسط تعليم الوالدين، مؤشر وجود رسوب سابق، مؤشر الغياب المرتفع (10 أيام فأكثر)، عدد مصادر الدعم، ونسبة الدراسة للخروج.",
    ),
    (
        "ما الفرق بين التصنيف (Classification) والانحدار (Regression)؟",
        "التصنيف يحدد هل الطالب ناجح أم معرض للخطر ومستوى خطورته؛ أما الانحدار فيتنبأ بالدرجة الرقمية الدقيقة للطالب من 0 إلى 20.",
    ),
    (
        "لماذا استخدمتم موازنة الفئات (Class Balancing) ولم تعتمدوا على Accuracy وحدها؟",
        "لأن ~78% ناجحون مقابل ~22% راسبون فقط؛ لو ركزنا على Accuracy وحدها قد يتجاهل النموذج الراسبين، لذلك وازنّا الأوزان وركزنا على ROC-AUC.",
    ),
    (
        "ما هي الخوارزميات التي قارنتم بينها وما الأفضل؟",
        "قارنّا 5 مصنّفات و5 نماذج انحدار؛ وتفوّقت خوارزمية Random Forest بتمييز ~0.79 مبكراً و ~0.98 نصفياً، وبانحدار يخطئ بأقل من علامة واحدة (MAE ≈ 0.90, R² ≈ 0.83).",
    ),
    (
        "ما أهم العوامل التي تؤثر على رسوب الطالب حسب النتائج؟",
        "من بداية الفصل: وجود رسوب سابق (failures) وكثرة الغياب والرغبة بالتعليم العالي. وبمنتصف الفصل: تسيطر علامة G2 تليها G1.",
    ),
    (
        "كيف قسمتم الطلبة في عنقدة K-Means (k = 4) وماذا نتج عنها؟",
        "فحصنا قيم k فاخترنا 4 مجموعات واضحة: المتفوقين (~34%)، المتوسطين (~39%)، المشتتين اجتماعياً (~18%)، ومجموعة الخطر (~9% ونسبة رسوبها ~77%).",
    ),
    (
        "ما فائدة Support و Confidence و Lift في قواعد Apriori؟",
        "تحدد قوة ووضوح القاعدة؛ مثلاً وجود رسوب سابق في الرياضيات يرفع احتمال الرسوب نحو ~2.8 ضعف مقارنة بالمعدل العام.",
    ),
    (
        "كيف يعمل الموقع الحي على الويب وما دور قاعدة بيانات Neon؟",
        "الواجهة مقسّمة إلى 4 تبويبات متسلسلة من Tab 1 إلى Tab 4 على Vercel، وتُخزَّن التوقعات الحية في قاعدة Neon Postgres، مع وجود تطبيق محلي احتياطي — وتفاصيل الباك إند يشرحها عمر.",
    ),
    (
        "كيف تضمنون صحة النتائج وعدم وجود أخطاء؟",
        "جميع الأرقام والرسومات الـ 14 مولّدة تلقائياً، ولدى عمر 10 اختبارات وحدة آلية (unittest) ناجحة 10/10 تتحقق من منع التسرب ومن جميع معادلات الكتاب.",
    ),
    (
        "ماذا أثبت اختبار Chi-Square والتطبيع (Ch. 3) في بياناتنا؟",
        "أثبت Chi-Square أن أهم عامل فئوي مرتبط بالرسوب هو وجود رسوب سابق (p < 0.001)، كما طبّقنا التطبيع الثلاثي (Min-Max, Z-Score, Decimal Scaling) وتجزئة الغياب إلى فئات.",
    ),
    (
        "ما الفرق بين ID3 و C4.5 و CART (Ch. 4) وأيها يختار الجذر؟",
        "ID3 يستخدم Information Gain (وقد يتحيز للمتغيرات متعددة القيم)، بينما C4.5 (Gain Ratio) و CART (Gini) يعدّلان التحيز ويختاران وجود رسوب سابق كجذر الشجرة.",
    ),
    (
        "كيف قيّمتم قواعد شجرة القرار (IF-THEN)؟ وما معنى Specificity؟",
        "استخرجنا 7 قواعد واضحة مع حساب Coverage وAccuracy لكل قاعدة (وصلت دقة قاعدة النجاح القوية إلى ~95% بالاختبار)، وحسبنا Specificity لتمييز الناجحين (~80% مبكراً، ~90% نصفياً).",
    ),
]


def _add_section_heading(doc, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    _set_rtl_para(p)
    _add_rtl_run(p, text, bold=True, size_pt=13.5, color_hex=NAVY_HEX)


def _add_two_col_table(doc, headers: Tuple[str, str], rows: List[Tuple[str, str]], col_widths=(2.15, 4.75)) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=2)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))

    for c_idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        cell.width = Inches(col_widths[c_idx])
        _set_cell_bg(cell, NAVY_HEX)
        _set_cell_margins(cell, top=60, bottom=60, left=95, right=95)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        _set_rtl_para(p, WD_ALIGN_PARAGRAPH.RIGHT)
        _add_rtl_run(p, h, bold=True, size_pt=10.5, color_hex="FFFFFF")

    for r_idx, (col1, col2) in enumerate(rows):
        row_cells = tbl.rows[r_idx + 1].cells
        for c_idx, val in enumerate((col1, col2)):
            cell = row_cells[c_idx]
            cell.width = Inches(col_widths[c_idx])
            if r_idx % 2 == 1:
                _set_cell_bg(cell, SOFT_BG_HEX)
            _set_cell_margins(cell, top=50, bottom=50, left=95, right=95)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            _set_rtl_para(p, WD_ALIGN_PARAGRAPH.RIGHT)
            _add_rtl_run(
                p,
                val,
                bold=(c_idx == 0),
                size_pt=9.5,
                color_hex=NAVY_HEX if c_idx == 0 else "1E293B",
            )


def _add_four_col_table(
    doc,
    headers: Tuple[str, str, str, str],
    rows: List[Tuple[str, str, str, str]],
    col_widths=(1.45, 2.35, 1.55, 1.55),
) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=4)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))

    for c_idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        cell.width = Inches(col_widths[c_idx])
        _set_cell_bg(cell, NAVY_HEX)
        _set_cell_margins(cell, top=65, bottom=65, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        _set_rtl_para(p, WD_ALIGN_PARAGRAPH.RIGHT)
        _add_rtl_run(p, h, bold=True, size_pt=10, color_hex="FFFFFF")

    for r_idx, row_vals in enumerate(rows):
        row_cells = tbl.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row_vals):
            cell = row_cells[c_idx]
            cell.width = Inches(col_widths[c_idx])
            if r_idx % 2 == 1:
                _set_cell_bg(cell, SOFT_BG_HEX)
            _set_cell_margins(cell, top=55, bottom=55, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            _set_rtl_para(p, WD_ALIGN_PARAGRAPH.RIGHT)
            _add_rtl_run(
                p,
                val,
                bold=(c_idx in (0, 3)),
                size_pt=9.5,
                color_hex=NAVY_HEX if c_idx == 0 else (TEAL_HEX if c_idx == 2 else "1E293B"),
            )


def generate_one_page_glossary() -> Path:
    """Create a standalone 1-page WhatsApp-friendly Arabic Glossary (.docx)."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = _configure_doc()
    for sec in doc.sections:
        sec.top_margin = Inches(0.5)
        sec.bottom_margin = Inches(0.5)
        sec.left_margin = Inches(0.6)
        sec.right_margin = Inches(0.6)

    _add_banner(
        doc,
        "قاموس المصطلحات والأرقام المبسّط — صفحة واحدة لجميع الفريق",
        f"{COURSE_INFO['course_name_ar']} ({COURSE_INFO['course_code']}) | {COURSE_INFO['instructor_ar']} | كل مصطلح بسطر واحد واضح قبل المناقشة",
    )
    _add_two_col_table(doc, ("المصطلح / الفكرة", "الشرح المبسط والرقم المقرّب"), GLOSSARY_ROWS, col_widths=(2.1, 5.2))

    p_tip = doc.add_paragraph()
    p_tip.paragraph_format.space_before = Pt(6)
    p_tip.paragraph_format.space_after = Pt(0)
    _set_rtl_para(p_tip)
    _add_rtl_run(p_tip, "قاعدة المناقشة: ", bold=True, size_pt=10, color_hex=NAVY_HEX)
    _add_rtl_run(
        p_tip,
        "الأرقام الدقيقة موجودة على السلايدات والموقع أمام الدكتور؛ يكفي حفظ الفكرة والتقريب، وأي سؤال عن الكود أو الباك إند يتولاه عمر (232414).",
        bold=False,
        size_pt=9.5,
        color_hex="065F46",
    )

    out_path = OUT_DIR / GLOSSARY_FILENAME
    doc.save(str(out_path))
    return out_path


def generate_master_study_guide() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = _configure_doc()

    _add_banner(
        doc,
        "الملخص الشامل للمشروع للدراسة والمناقشة — لجميع أعضاء الفريق (7 طلاب)",
        f"{COURSE_INFO['course_name_ar']} ({COURSE_INFO['course_code']}) — الشعبة {COURSE_INFO['section']} | {COURSE_INFO['instructor_ar']} | الموقع الحي: {LIVE_DEMO_URL}",
    )

    # Callout intro box
    intro_tbl = doc.add_table(rows=1, cols=1)
    intro_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    intro_tbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    ic = intro_tbl.rows[0].cells[0]
    ic.width = Inches(6.9)
    _set_cell_bg(ic, SCRIPT_BG_HEX)
    _set_cell_margins(ic, top=100, bottom=100, left=140, right=140)
    ip = ic.paragraphs[0]
    ip.paragraph_format.space_after = Pt(3)
    _set_rtl_para(ip)
    _add_rtl_run(ip, "كيف تستخدم هذا الملف قبل المناقشة (ببساطة بدون حفظ أرقام معقدة)؟", bold=True, size_pt=12, color_hex="065F46")
    ip2 = ic.add_paragraph()
    ip2.paragraph_format.space_after = Pt(0)
    ip2.paragraph_format.line_spacing = 1.3
    _set_rtl_para(ip2)
    _add_rtl_run(
        ip2,
        "هدف هذا الدليل أن يفهم كل طالب من الأعضاء السبعة المشروع كاملاً بترتيب الموقع التدريجي (Tab 1 → Tab 4). "
        "لا تحفظوا الكسور العشرية (يكفي التقريب مثل ~78% و 0.98 وأقل من علامة واحدة)، وأي سؤال عن السورس كود يتولاه عمر (232414).",
        bold=False,
        size_pt=10.5,
        color_hex="064E3B",
    )

    # Section 0: Built-in Glossary right at the start
    _add_section_heading(doc, "أولاً (قبل البداية): قاموس المصطلحات المبسّط (اقرأه في 3 دقائق)")
    _add_two_col_table(doc, ("المصطلح / الفكرة", "المعنى المبسط والرقم المقرّب"), GLOSSARY_ROWS)

    # Section 1: Big Picture
    _add_section_heading(doc, "ثانياً: فكرة المشروع كاملة في دقيقة واحدة")
    p_idea = doc.add_paragraph()
    p_idea.paragraph_format.line_spacing = 1.35
    p_idea.paragraph_format.space_after = Pt(4)
    _set_rtl_para(p_idea)
    _add_rtl_run(
        p_idea,
        "• العنوان: التنبؤ بالأداء الأكاديمي للطلبة باستخدام تقنيات تنقيب البيانات التعليمية.\n"
        "• المشكلة والهدف: نريد مساعدة المدرسة والمرشد الأكاديمي على اكتشاف الطلبة المعرضين للرسوب مبكراً وتوقع علامتهم النهائية (G3 من 20، والنجاح من 10 فما فوق) قبل انتهاء الفصل.\n"
        "• الفكرة الإبداعية المميزة: فصلنا المشكلة إلى سيناريوهين: Scenario A للإنذار المبكر من بداية الفصل بدون G1 و G2، و Scenario B للمتابعة النصفية بعد ظهور G1 و G2.\n"
        "• المخرجات العملية: 5 نماذج تصنيف + 5 نماذج انحدار + عنقدة K-Means + قواعد Apriori + 14 رسماً بيانياً + موقع ويب متسلسل من 4 تبويبات (Tab 1 → Tab 4).",
        bold=False,
        size_pt=10.5,
        color_hex="1E293B",
    )

    # Section 2: Golden Numbers
    doc.add_page_break()
    _add_section_heading(doc, "ثالثاً: ورقة الأرقام المقرّبة الأساسية (للمراجعة السريعة)")
    _add_two_col_table(doc, ("البند", "الرقم والمعلومة السهلة"), GOLDEN_NUMBERS)

    # Section 3: Sequential Website Order & "What We Used"
    doc.add_page_break()
    _add_section_heading(doc, "رابعاً: تسلسل العرض المتدرج حسب الموقع (Tab 1 → Tab 4) وشو استخدم كل دور")
    _add_four_col_table(
        doc,
        ("الدور", "شو استخدمنا بجزئيتك (بديل الكود)", "الجزئية الظاهرة في الموقع", "الطالب المسؤول والشرائح"),
        KDD_JOURNEY_ROWS,
    )

    p_code_rule = doc.add_paragraph()
    p_code_rule.paragraph_format.space_before = Pt(4)
    p_code_rule.paragraph_format.space_after = Pt(4)
    _set_rtl_para(p_code_rule)
    _add_rtl_run(p_code_rule, "قاعدة شرح الكود والباك إند: ", bold=True, size_pt=10.5, color_hex=NAVY_HEX)
    _add_rtl_run(
        p_code_rule,
        "جميع تفاصيل السورس كود والباك إند وقاعدة بيانات Neon والاختبارات الآلية (10/10) يتولاه قائد الفريق عمر ابراهيم العتوم (232414) وحده في حال سأل الدكتور عن الكود؛ "
        "بينما يركّز باقي أعضاء الفريق على شرح الفكرة، شو استخدموا بجزئيتهم، وشو بتحل في الموقع.",
        bold=False,
        size_pt=10,
        color_hex="0F172A",
    )

    p_team = doc.add_paragraph()
    p_team.paragraph_format.space_before = Pt(4)
    p_team.paragraph_format.space_after = Pt(2)
    _set_rtl_para(p_team)
    _add_rtl_run(
        p_team,
        "ترتيب الفريق المتسلسل (" + ", ".join(f"{c['idx']}. {c['name_ar']} ({c['student_id']})" for c in CARDS) + ").",
        bold=False,
        size_pt=9.5,
        color_hex="475569",
    )

    # Section 4: Project Folders & Live App Architecture
    _add_section_heading(doc, "خامساً: مكونات المشروع والتطبيق الحي (ماذا يوجد في كل مجلد؟)")
    _add_two_col_table(doc, ("المجلد / المكون", "وظيفته ومحتواه"), PROJECT_COMPONENTS, col_widths=(2.0, 4.9))

    # Section 5: 18 Cross-Team Questions
    doc.add_page_break()
    _add_section_heading(doc, "سادساً: بنك الأسئلة الشاملة من الدكتور (18 سؤالاً وإجاباتها المختصرة للجميع)")

    qtbl = doc.add_table(rows=len(COMPREHENSIVE_QAS), cols=1)
    qtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    qtbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    for idx, (q, a) in enumerate(COMPREHENSIVE_QAS):
        qc = qtbl.rows[idx].cells[0]
        qc.width = Inches(6.9)
        if idx % 2 == 0:
            _set_cell_bg(qc, SOFT_BG_HEX)
        _set_cell_margins(qc, top=75, bottom=75, left=120, right=120)
        qp = qc.paragraphs[0]
        qp.paragraph_format.space_after = Pt(2)
        _set_rtl_para(qp)
        _add_rtl_run(qp, f"س{idx + 1}: {q}", bold=True, size_pt=10.5, color_hex=NAVY_HEX)
        ap = qc.add_paragraph()
        ap.paragraph_format.space_after = Pt(0)
        ap.paragraph_format.line_spacing = 1.25
        _set_rtl_para(ap)
        _add_rtl_run(ap, f"ج: {a}", bold=False, size_pt=10.5, color_hex="334155")

    out_path = OUT_DIR / MASTER_FILENAME
    doc.save(str(out_path))
    return out_path


if __name__ == "__main__":
    p_master = generate_master_study_guide()
    p_gloss = generate_one_page_glossary()
    print(f"Generated master study guide: {p_master} ({p_master.stat().st_size} bytes)")
    print(f"Generated 1-page glossary:   {p_gloss} ({p_gloss.stat().st_size} bytes)")
