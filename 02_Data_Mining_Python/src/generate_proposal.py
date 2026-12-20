"""Generate the official Arabic RTL Proposal Word document for all 7 team members."""

from __future__ import annotations

import copy
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

from config import COURSE_INFO, PROJECT_ROOT, PROPOSAL_DIR, TEAM_MEMBERS


def _set_rtl_paragraph(p) -> None:
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        pPr.append(OxmlElement("w:bidi"))


def _add_rtl_run(p, text: str, bold: bool = False, size_pt: float = 11.5, color_hex: str = "000000"):
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Times New Roman"
    r.font.size = Pt(size_pt)
    r.font.color.rgb = RGBColor.from_string(color_hex)
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:cs"), "Times New Roman")
    rFonts.set(qn("w:hint"), "cs")
    if rPr.find(qn("w:rtl")) is None:
        rPr.append(OxmlElement("w:rtl"))
    szCs = rPr.find(qn("w:szCs"))
    if szCs is None:
        szCs = OxmlElement("w:szCs")
        rPr.append(szCs)
    szCs.set(qn("w:val"), str(int(size_pt * 2)))
    return r


def _fill_cell_lines(cell, lines: list[str], size_pt: float = 10.5, bold: bool = False) -> None:
    # Clear existing paragraphs cleanly while keeping the first paragraph
    for p in list(cell.paragraphs)[1:]:
        p._element.getparent().remove(p._element)
    first_p = cell.paragraphs[0]
    first_p.clear()
    _set_rtl_paragraph(first_p)
    _add_rtl_run(first_p, lines[0], bold=bold, size_pt=size_pt)
    for line in lines[1:]:
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        _set_rtl_paragraph(p)
        _add_rtl_run(p, line, bold=bold, size_pt=size_pt)


def _insert_paragraph_after(anchor_p, text: str, bold: bool = False, size_pt: float = 11.5):
    new_p = OxmlElement("w:p")
    anchor_p._p.addnext(new_p)
    from docx.text.paragraph import Paragraph
    p = Paragraph(new_p, anchor_p._parent)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.35
    pPr = p._p.get_or_add_pPr()
    bidi = OxmlElement("w:bidi")
    pPr.append(bidi)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:right"), "520")
    pPr.append(ind)
    _add_rtl_run(p, text, bold=bold, size_pt=size_pt, color_hex="1F2937")
    return p


def generate_proposal(output_path: Path | None = None) -> Path:
    """Create the updated 7-member Arabic RTL proposal using the university template."""
    template_path = PROJECT_ROOT / "النموذج الاول مشروع.docx"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    doc = Document(str(template_path))
    tbl = doc.tables[0]

    # Row 1: Course Name & All 7 Student Names
    _fill_cell_lines(tbl.rows[1].cells[1], [COURSE_INFO["course_name_ar"]], size_pt=10.5, bold=True)
    _fill_cell_lines(
        tbl.rows[1].cells[3],
        [f"{m['idx']}- {m['name_ar']}" for m in TEAM_MEMBERS],
        size_pt=10.0,
    )

    # Row 2: Course Code & All 7 University IDs
    _fill_cell_lines(tbl.rows[2].cells[1], [COURSE_INFO["course_code"]], size_pt=10.5, bold=True)
    _fill_cell_lines(
        tbl.rows[2].cells[3],
        [f"{m['idx']}- {m['student_id']}" for m in TEAM_MEMBERS],
        size_pt=10.0,
    )

    # Row 3: Instructor & Section
    _fill_cell_lines(
        tbl.rows[3].cells[1],
        [f"{COURSE_INFO['instructor_ar']} ({COURSE_INFO['schedule_ar']})"],
        size_pt=10.0,
    )
    _fill_cell_lines(
        tbl.rows[3].cells[3],
        [f"{COURSE_INFO['section']} — {COURSE_INFO['faculty_ar']}"],
        size_pt=10.0,
    )

    # Map the 6 section heading paragraphs and insert rich academic Arabic responses after each
    section_bodies = {
        "1. عنوان المشروع:": (
            "التنبؤ بالأداء الأكاديمي للطلبة وكشف المعرضين لخطر الرسوب باستخدام تقنيات تنقيب البيانات التعليمية "
            "(Student Academic Performance Prediction Using Educational Data Mining — UCI Student Performance Dataset)."
        ),
        "2. مشكلة المشروع وأهدافه:": (
            "المشكلة: يواجه المعلمون وإدارات المدارس صعوبة في الاكتشاف المبكر للطلبة المعرضين للتعثر أو الرسوب (G3 < 10) "
            "قبل تراكم الفجوات التعليمية في نهاية الفصل الدراسي، نظراً لتداخل العوامل الديموغرافية والاجتماعية والسلوكية والأكاديمية. "
            "الأهداف والقيمة المضافة: (1) دمج مجموعتي بيانات UCI للرياضيات (395 سجلاً) والبرتغالية (649 سجلاً) في قاعدة موحدة تضم 1,044 سجلاً "
            "مع تحديد الطلبة المشتركين (382 زوجاً) ومنع تسرب البيانات عبر التقسيم المعتمد على هوية الطالب (Group-Aware Splitting)؛ "
            "(2) بناء نظام تنبؤ مزدوج السيناريو: السيناريو المبكر (Scenario A بدون G1 وG2) للإنذار المبكر، وسيناريو منتصف الفصل (Scenario B مع G1 وG2)؛ "
            "(3) التنبؤ بالدرجة النهائية G3 (0–20) عبر خوارزميات الانحدار وتصنيف مستوى الخطورة (ثنائي وثلاثي المستويات)؛ "
            "(4) تقديم توصيات تدخل أكاديمي قابلة للتنفيذ وأقرب 5 حالات طلابية مشابهة عبر تطبيق ويب تفاعلي."
        ),
        "3. الارتباط بالمنهج:": (
            "يرتبط المشروع ارتباطاً مباشراً بكتاب المساق المعتمد (Han, Kamber & Pei, 3rd ed.) عبر الفصول والنظريات التالية: "
            "• الفصل الأول (Ch01): تطبيق خطوات عملية اكتشاف المعرفة في قواعد البيانات (KDD) الثماني كاملةً بدءاً من اختيار البيانات ودمجها وصولاً إلى تقييم المعرفة ونشرها. "
            "• الفصل الثاني (Ch02): تصنيف الخصائص الـ 33 حسب أنواع البيانات (Nominal, Symmetric/Asymmetric Binary, Ordinal, Ratio-Scaled Numeric)، "
            "حساب مقاييس النزعة المركزية والتشتت وملخص الأعداد الخمسة (Five-Number Summary)، كشف القيم الشاذة بقاعدة (1.5 × IQR)، "
            "رسم المخططات (Boxplot, Histogram, Quantile, Q-Q, Scatter)، وتطبيق معادلة مصفوفة التباين للبيانات المختلطة (Mixed-Type Dissimilarity Matrix — Slide 37) ومقارنتها بمسافات Minkowski (L1, L2, L∞) وCosine. "
            "• فصول التصنيف والتنبؤ والعنقدة وقواعد الارتباط (Ch06–Ch10): خوارزميات Classification وRegression وأشجار القرار والغابات العشوائية، وعنقدة K-Means، واستخراج قواعد الارتباط Apriori (Support, Confidence, Lift)."
        ),
        "4. الفكرة البرمجية وأدوات التنفيذ:": (
            "تطوير خط أنابيب برمجي معياري متكامل بلغة Python 3.15 يبدأ بتحميل ودمج بيانات UCI وفحص النظريات الإحصائية وحساب مصفوفة التباين، "
            "ثم تدريب ومقارنة 5 نماذج تصنيف (Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, MLP) "
            "و5 نماذج انحدار (Ridge, Decision Tree, Random Forest, Gradient Boosting, SVR) عبر التحقق المتقاطع 5-Fold Group CV، "
            "يُضاف إليها التنقيب الوصفي (K-Means Personas وApriori Association Rules). "
            "الأدوات والمكتبات: Python, pandas, numpy, scikit-learn, scipy, matplotlib, seaborn, joblib, Jupyter Notebook, "
            "بالإضافة إلى واجهة عرض حي تفاعلية بـ Streamlit من 5 تبويبات (لوحة قياس، التنبؤ لطالب واحد مع أقرب 5 طلبة عبر Ch02، فحص دفعات CSV، مختبر نظريات Ch02، ومقارنة النماذج)."
        ),
        "5. المخرجات المتوقعة:": (
            "• كود مصدري معياري موثق وقابل للتشغيل وإعادة الإنتاج (04_src/) مع حزمة اختبارات آلية للتحقق من المعادلات ومنع تسرب البيانات. "
            "• دفتر Jupyter تفاعلي منفذ بالكامل (Student_Performance_KDD_Walkthrough.ipynb) يوثق خطوات KDD الثماني. "
            "• تطبيق ويب تفاعلي بالـ Streamlit للعرض الحي (Live Demo) أمام مدرس المادة. "
            "• التقرير المرحلي (الأسبوع 8) والتقرير النهائي الشامل من 8 فصول (الأسبوع 13) وفق هيكل المساق المعتمد، مدعوماً بـ 14 رسماً بيانياً بدقة 300 DPI. "
            "• عرض تقديمي مرئي احترافي (17 شريحة) ودليل توزيع الأدوار والمناقشة للأعضاء السبعة (الأسبوع 14–15)."
        ),
        "6. الخطة الزمنية المصغرة:": (
            "• المحطة الأولى (الأسبوع 4): اعتماد مقترح المشروع المحدث للطلبة السبعة وتجهيز بيئة Python وجمع بيانات UCI وفحصها. "
            "• المحطة الثانية (الأسبوع 8): تسليم التقرير المرحلي (Progress Report) مع النسخة الأولية من الكود (Prototype) ونتائج Ch02 والتحليل الاستكشافي EDA. "
            "• المحطة الثالثة (الأسبوع 13): إتمام تدريب ومقارنة جميع نماذج التصنيف والانحدار والعنقدة وقواعد الارتباط، والاختبارات الآلية، وتسليم الكود النهائي والتقرير الشامل (8 فصول). "
            "• المحطة الرابعة (الأسبوع 14–15): إجراء العرض الحي (Live Demo) لتطبيق Streamlit وتقديم العرض المرئي والمناقشة أمام د. جواد الرواشدة."
        ),
    }

    for p in list(doc.paragraphs):
        txt = p.text.strip()
        for prefix, body_text in section_bodies.items():
            if txt.startswith(prefix):
                _insert_paragraph_after(p, body_text, bold=False, size_pt=11.0)
                break

    if output_path is None:
        output_path = PROPOSAL_DIR / "النموذج_الأول_مقترح_المشروع_الفريق_الكامل.docx"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"Saved Arabic proposal to {output_path}")
    return output_path


if __name__ == "__main__":
    generate_proposal()
