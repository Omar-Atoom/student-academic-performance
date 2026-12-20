"""Generate a sleek 9-slide PowerPoint deck using the new Obsidian Dark Glass UI screenshots."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from config import COURSE_INFO, FIGURES_DIR, METRICS_DIR, PRESENTATION_DIR

OBSIDIAN = RGBColor(0x09, 0x09, 0x0B)
CARD_DARK = RGBColor(0x18, 0x18, 0x1B)
BORDER_DARK = RGBColor(0x3F, 0x3F, 0x46)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ZINC_300 = RGBColor(0xD4, 0xD4, 0xD8)
ZINC_400 = RGBColor(0xA1, 0xA1, 0xAA)
EMERALD = RGBColor(0x10, 0xB9, 0x81)
SKY = RGBColor(0x0E, 0xA5, 0xE9)
ROSE = RGBColor(0xF4, 0x3F, 0x5E)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
VIOLET = RGBColor(0x8B, 0x5C, 0xF6)
BLUE = RGBColor(0x3B, 0x82, 0xF6)
SILVER = RGBColor(0xE4, 0xE4, 0xE7)

TOTAL_SLIDES = 9
LIVE_URL = "https://student-academic-performance-five.vercel.app"

TEAM_ROWS = [
    ("1", "Omar Ibrahim Atoom", "232414", "Overview", "Slides 1, 2, 9"),
    ("2", "Ali Hasan Atoom", "242038", "البيانات والمواد (/Subjects)", "Slide 3"),
    ("3", "Obada Abdullah Al-Raoush", "230762", "أسباب الرسوب (/RiskFactors)", "Slide 4"),
    ("4", "Arafa Nimer Halawah", "221780", "الفحص المبكر (/EarlyCheck)", "Slide 5"),
    ("5", "Zaid Abdelkarim Al-Harahsheh", "230165", "الغيابات والجودة (/QualityIQR)", "Slide 6"),
    ("6", "Kareem Fawzi Zureiqat", "231583", "مجموعات الطلبة (/StudentGroups)", "Slide 7"),
    ("7", "Shurahbil Jamal Alwan", "231770", "منتصف الفصل و CSV (/MidtermCSV)", "Slide 8"),
]


def _new_slide(prs: Presentation, title: str, subtitle: str, accent: RGBColor):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = OBSIDIAN
    bg.line.fill.background()

    accent_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.06))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = accent
    accent_bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.2), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    r = p.add_run()
    r.text = title
    r.font.name = "Calibri"
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.RIGHT
    r2 = p2.add_run()
    r2.text = subtitle
    r2.font.name = "Calibri"
    r2.font.size = Pt(12.5)
    r2.font.color.rgb = accent

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(7.06), Inches(12.23), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_DARK
    line.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.11), Inches(12.2), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.alignment = PP_ALIGN.CENTER
    fr = fp.add_run()
    fr.text = f"Data Mining ({COURSE_INFO['course_code']})  •  {COURSE_INFO['instructor_en']}  •  Slide {len(prs.slides)} / {TOTAL_SLIDES}"
    fr.font.name = "Calibri"
    fr.font.size = Pt(10)
    fr.font.color.rgb = ZINC_400
    return slide


def _add_card(slide, left: float, top: float, width: float, height: float, heading: str, items: list[str], formula: str, pill: str, accent: RGBColor):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_DARK
    card.line.color.rgb = BORDER_DARK

    hairline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.3), Inches(top + 0.01), Inches(width - 0.6), Inches(0.04))
    hairline.fill.solid()
    hairline.fill.fore_color.rgb = accent
    hairline.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.22), Inches(width - 0.44), Inches(2.9))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.RIGHT
    p0.space_after = Pt(12)
    r0 = p0.add_run()
    r0.text = heading
    r0.font.name = "Calibri"
    r0.font.size = Pt(18)
    r0.font.bold = True
    r0.font.color.rgb = WHITE
    for item in items:
        p = tf.add_paragraph()
        p.alignment = PP_ALIGN.RIGHT
        p.space_after = Pt(10)
        r = p.add_run()
        r.text = f"{item}  •"
        r.font.name = "Calibri"
        r.font.size = Pt(13.5)
        r.font.color.rgb = ZINC_300

    fbox = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left + 0.2), Inches(top + height - 1.95), Inches(width - 0.4), Inches(0.95))
    fbox.adjustments[0] = 0.06
    fbox.fill.solid()
    fbox.fill.fore_color.rgb = OBSIDIAN
    fbox.line.color.rgb = accent
    ftb = slide.shapes.add_textbox(Inches(left + 0.28), Inches(top + height - 1.85), Inches(width - 0.56), Inches(0.75))
    ftf = ftb.text_frame
    ftf.word_wrap = True
    fp = ftf.paragraphs[0]
    fp.alignment = PP_ALIGN.CENTER
    fr = fp.add_run()
    fr.text = formula
    fr.font.name = "Consolas"
    fr.font.size = Pt(10.5)
    fr.font.bold = True
    fr.font.color.rgb = WHITE

    pbox = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left + 0.2), Inches(top + height - 0.85), Inches(width - 0.4), Inches(0.65))
    pbox.adjustments[0] = 0.08
    pbox.fill.solid()
    pbox.fill.fore_color.rgb = OBSIDIAN
    pbox.line.color.rgb = accent
    ptb = slide.shapes.add_textbox(Inches(left + 0.26), Inches(top + height - 0.78), Inches(width - 0.52), Inches(0.5))
    pp = ptb.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pr = pp.add_run()
    pr.text = pill
    pr.font.name = "Calibri"
    pr.font.size = Pt(13)
    pr.font.bold = True
    pr.font.color.rgb = accent


def _add_picture_fit(slide, fig_name: str, left: float, top: float, max_w: float, max_h: float, accent: RGBColor, caption: str = ""):
    path = FIGURES_DIR / fig_name
    if not path.exists():
        return
    with Image.open(path) as img:
        iw, ih = img.size
    cap_space = 0.34 if caption else 0.0
    avail_h = max_h - cap_space
    scale = min(max_w / iw, avail_h / ih)
    draw_w = iw * scale
    draw_h = ih * scale
    x = left + (max_w - draw_w) / 2
    y = top + (avail_h - draw_h) / 2

    frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x - 0.05), Inches(y - 0.05), Inches(draw_w + 0.1), Inches(draw_h + 0.1))
    frame.adjustments[0] = 0.015
    frame.fill.solid()
    frame.fill.fore_color.rgb = CARD_DARK
    frame.line.color.rgb = accent
    frame.line.width = Pt(1.0)
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(draw_w), height=Inches(draw_h))

    if caption:
        ctb = slide.shapes.add_textbox(Inches(left), Inches(y + draw_h + 0.07), Inches(max_w), Inches(0.28))
        cp = ctb.text_frame.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        cr = cp.add_run()
        cr.text = caption
        cr.font.name = "Calibri"
        cr.font.size = Pt(10.5)
        cr.font.color.rgb = ZINC_400


def _add_kpi_tile(slide, left: float, top: float, width: float, height: float, big: str, label: str, sub: str, accent: RGBColor):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.08
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_DARK
    card.line.color.rgb = accent
    tb = slide.shapes.add_textbox(Inches(left + 0.14), Inches(top + 0.28), Inches(width - 0.28), Inches(height - 0.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = big
    r1.font.name = "Consolas"
    r1.font.size = Pt(34)
    r1.font.bold = True
    r1.font.color.rgb = accent
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(8)
    r2 = p2.add_run()
    r2.text = label
    r2.font.name = "Calibri"
    r2.font.size = Pt(14)
    r2.font.bold = True
    r2.font.color.rgb = WHITE
    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(4)
    r3 = p3.add_run()
    r3.text = sub
    r3.font.name = "Calibri"
    r3.font.size = Pt(11.5)
    r3.font.color.rgb = ZINC_400


def generate_presentation(output_path: Path | None = None) -> Path:
    with open(METRICS_DIR / "data_integration_summary.json", encoding="utf-8") as f:
        integ = json.load(f)
    with open(METRICS_DIR / "modeling_results.json", encoding="utf-8") as f:
        mod = json.load(f)

    early_pct = round(mod["scenario_a_early"]["best_binary_model"]["roc_auc"] * 100)
    mid_acc = round(mod["scenario_b_midterm"]["best_binary_model"]["accuracy"] * 100)
    mid_mae = mod["scenario_b_midterm"]["best_regression_model"]["mae"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Cover & Team
    s1 = _new_slide(prs, "Student Academic Performance Prediction", f"Data Mining ({COURSE_INFO['course_code']}, Sec {COURSE_INFO['section']})  •  {COURSE_INFO['instructor_en']}", SILVER)
    sub_box = s1.shapes.add_textbox(Inches(0.55), Inches(1.25), Inches(12.2), Inches(0.8))
    sp = sub_box.text_frame.paragraphs[0]
    sp.alignment = PP_ALIGN.RIGHT
    sr = sp.add_run()
    sr.text = "التنبؤ بالأداء الأكاديمي للطلبة — منصة Obsidian Dark Glass بـ 6 أقسام تفاعلية"
    sr.font.name = "Calibri"
    sr.font.size = Pt(18)
    sr.font.color.rgb = ZINC_300

    tbl_shape = s1.shapes.add_table(1 + len(TEAM_ROWS), 5, Inches(0.55), Inches(2.2), Inches(12.2), Inches(4.2))
    tbl = tbl_shape.table
    for i, cw in enumerate([0.6, 3.2, 1.3, 5.2, 1.9]):
        tbl.columns[i].width = Inches(cw)
    for ci, h in enumerate(["#", "Name", "ID", "Module", "Slides"]):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = CARD_DARK
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if ci in (0, 2, 4) else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h
        r.font.name = "Calibri"
        r.font.size = Pt(12)
        r.font.bold = True
        r.font.color.rgb = EMERALD
    for ri, rvals in enumerate(TEAM_ROWS):
        for ci, val in enumerate(rvals):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = OBSIDIAN if ri % 2 == 0 else CARD_DARK
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci in (0, 2, 4) else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = "Calibri"
            r.font.size = Pt(11.5)
            r.font.color.rgb = WHITE if ci == 1 else ZINC_300

    # Slide 2: Overview Landing (Omar)
    s2 = _new_slide(prs, "Overview — فكرة المشروع والواجهة الرئيسية", "Omar Atoom (232414)  •  Landing Page → Start", SILVER)
    _add_picture_fit(s2, "dark_00_landing.png", 0.5, 1.35, 7.35, 5.4, SILVER, "Overview Landing (Obsidian Dark Glass)")
    _add_card(
        s2, 8.05, 1.35, 4.75, 5.4,
        "المشكلة والحل",
        ["اكتشاف ضعف الطالب متأخراً يكلفه الرسوب", "22% من الطلاب يرسبون (G3 < 10)", "واجهة Overview تقود إلى 6 أدوات تفاعلية", "فريق العمل مرتب بالإنجليزي أسفل الصفحة"],
        "Pass Rate (%) = (N_pass / N_total) × 100",
        "1,044 Students  •  78% Pass Rate",
        SILVER,
    )

    # Slide 3: Subjects Interactive (Ali)
    s3 = _new_slide(prs, "البيانات والمواد (/Subjects)", "Ali Atoom (242038)  •  Interactive Checkboxes & Pass Slider", SKY)
    _add_picture_fit(s3, "dark_01_subjects.png", 0.5, 1.35, 7.35, 5.4, SKY, "Interactive G3 Distribution & CSV Export")
    _add_card(
        s3, 8.05, 1.35, 4.75, 5.4,
        "محاكي نسبة النجاح",
        ["395 رياضيات (67.1%) + 649 برتغالية (84.6%)", "Checkboxes لاختيار المادة مباشرةً", "مؤشر تفاعلي لتغيير علامة النجاح G3", "تنزيل جدول التوزيع كملف CSV"],
        "Pass(s,t) = (N_pass(s,t) / N(s)) × 100",
        "Math 67.1%  •  Portuguese 84.6%",
        SKY,
    )

    # Slide 4: Risk Factors Interactive (Obada)
    s4 = _new_slide(prs, "أسباب الرسوب (/RiskFactors)", "Obada Al-Raoush (230762)  •  Interactive Simulator", ROSE)
    _add_picture_fit(s4, "dark_02_reasons.png", 0.5, 1.35, 7.35, 5.4, ROSE, "Interactive Prior Failures & Study Time Simulator")
    _add_card(
        s4, 8.05, 1.35, 4.75, 5.4,
        "محاكي عوامل الخطر",
        ["0 رسوب سابق ← 15.0% رسوب", "1 رسوب سابق ← يقفز إلى 48.3%", "2–3 رسوب سابق ← 67% إلى 70%", "Checkbox التخطيط للجامعة يغيّر المعدل"],
        "Fail Rate(c) = (N_fail(c) / N(c)) × 100",
        "Prior Failures = #1 Risk Driver",
        ROSE,
    )

    # Slide 5: Early Check (Arafa)
    s5 = _new_slide(prs, "الفحص المبكر (/EarlyCheck)", "Arafa Halawah (221780)  •  Start of Term (No G1/G2)", AMBER)
    _add_picture_fit(s5, "dark_03_early.png", 0.5, 1.35, 7.35, 5.4, AMBER, "Early Warning Predictor + BorderBeam Gauges")
    _add_card(
        s5, 8.05, 1.35, 4.75, 5.4,
        "فحص من اليوم الأول",
        ["يعمل بدون علامات G1 أو G2", "3 أزرار أمثلة جاهزة للتجربة", "توصيات عربية فورية للمرشد", "تنزيل تقرير الطالب كملف CSV"],
        "P(Fail) = 1 / (1 + e^(−z))",
        f"Early Reliability: {early_pct}%",
        AMBER,
    )

    # Slide 6: Quality & Absences IQR Tester (Zaid)
    s6 = _new_slide(prs, "الغيابات والجودة (/QualityIQR)", "Zaid Al-Harahsheh (230165)  •  Live IQR Tester & CSV Upload", VIOLET)
    _add_picture_fit(s6, "dark_04_absences.png", 0.5, 1.35, 7.35, 5.4, VIOLET, "Interactive IQR Calculator & Absence CSV Scanner")
    _add_card(
        s6, 8.05, 1.35, 4.75, 5.4,
        "حاسبة الغيابات الشاذة",
        ["370 طالباً مشتركاً مفصولين (0 تداخل)", "تغيير Q1 و Q3 ومعامل Tukey (1.5×/3.0×)", "اختبار غياب طالب فوراً (الحد: 15 يوماً)", "رفع ملف غياب CSV لفحص الشواذ"],
        "Upper Fence = Q3 + k × (Q3 − Q1)",
        "15 Days Limit  •  54 Alerts Kept",
        VIOLET,
    )

    # Slide 7: Student Groups Classifier (Kareem)
    s7 = _new_slide(prs, "مجموعات الطلبة (/StudentGroups)", "Kareem Zureiqat (231583)  •  Live K-Means & Risk Rules", BLUE)
    _add_picture_fit(s7, "dark_05_groups.png", 0.5, 1.35, 7.35, 5.4, BLUE, "Live K-Means Group Classifier & Lift Filter")
    _add_card(
        s7, 8.05, 1.35, 4.75, 5.4,
        "مصنّف المجموعات الأربع",
        ["تحديث المسافة الإقليدية لحظياً لكل طالب", "المجموعة 4 (الخطر العالي): رسوب 77.3%", "فلتر Min Lift و Checkboxes لقواعد الخطر", "تنزيل القواعد المصفّاة CSV"],
        "Lift(A→B) = Confidence(A→B) / P(B)",
        "Math + Failure → 2.84× Higher Risk",
        BLUE,
    )

    # Slide 8: Mid-Term & CSV (Shurahbil)
    s8 = _new_slide(prs, "منتصف الفصل و CSV (/MidtermCSV)", "Shurahbil Alwan (231770)  •  MAE Tester & Batch Screener", EMERALD)
    _add_picture_fit(s8, "dark_06_midterm.png", 0.5, 1.35, 7.35, 5.4, EMERALD, "Mid-Term Predictor, MAE Tester & 25-Student CSV Batch")
    _add_card(
        s8, 8.05, 1.35, 4.75, 5.4,
        "أقوى نتيجة + فحص صف كامل",
        ["إضافة G1 و G2 ترفع الدقة إلى 90.6%", "مختبر خطأ تفاعلي |الحقيقية − المتوقعة|", "فحص 25 طالباً بضغطة زر أو رفع CSV", "مقارنة 5 نماذج ML (Random Forest الأول)"],
        "MAE = (1 / n) × Σ |y_i − ŷ_i|",
        f"Accuracy: {mid_acc}%  •  MAE: {mid_mae:.2f} / 20",
        EMERALD,
    )

    # Slide 9: Final Summary & QR
    s9 = _new_slide(prs, "Final Results & Live Platform", f"Thank You!  •  {LIVE_URL}", EMERALD)
    _add_kpi_tile(s9, 0.55, 1.5, 2.85, 2.1, f"{integ['integrated_rows']:,}", "Students", "Math + Portuguese (0 missing)", SILVER)
    _add_kpi_tile(s9, 3.65, 1.5, 2.85, 2.1, f"{early_pct}%", "Early Check", "Before Exams (No G1/G2)", AMBER)
    _add_kpi_tile(s9, 6.75, 1.5, 2.85, 2.1, f"{mid_acc}%", "Mid-Term Acc", "With G1 & G2 Grades", EMERALD)
    _add_kpi_tile(s9, 9.85, 1.5, 2.9, 2.1, f"{mid_mae:.2f} pts", "Avg Error", "Out of 20 (< 1 point!)", ROSE)

    scard = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(4.0), Inches(8.6), Inches(2.75))
    scard.adjustments[0] = 0.05
    scard.fill.solid()
    scard.fill.fore_color.rgb = CARD_DARK
    scard.line.color.rgb = BORDER_DARK
    stb = s9.shapes.add_textbox(Inches(0.8), Inches(4.22), Inches(8.1), Inches(2.3))
    stf = stb.text_frame
    stf.word_wrap = True
    sp0 = stf.paragraphs[0]
    sp0.alignment = PP_ALIGN.RIGHT
    sp0.space_after = Pt(10)
    sr0 = sp0.add_run()
    sr0.text = "ملخص المنصة التقني"
    sr0.font.name = "Calibri"
    sr0.font.size = Pt(18)
    sr0.font.bold = True
    sr0.font.color.rgb = WHITE
    for line in [
        "تحليل البيانات والنماذج: Python (pandas, scikit-learn) على بيانات UCI •",
        "الموقع التفاعلي: Next.js + React + Tailwind CSS + Recharts •",
        "الاستضافة والنشر الحي: Vercel (بدون خوادم أو قواعد بيانات إضافية) •",
        f"{LIVE_URL} :Live Link •",
    ]:
        sp = stf.add_paragraph()
        sp.alignment = PP_ALIGN.RIGHT
        sp.space_after = Pt(8)
        sr = sp.add_run()
        sr.text = line
        sr.font.name = "Calibri"
        sr.font.size = Pt(13.5)
        sr.font.color.rgb = ZINC_300

    qrc = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.45), Inches(4.0), Inches(3.3), Inches(2.75))
    qrc.adjustments[0] = 0.05
    qrc.fill.solid()
    qrc.fill.fore_color.rgb = WHITE
    qr_path = FIGURES_DIR / "live_demo_qr.png"
    if qr_path.exists():
        s9.shapes.add_picture(str(qr_path), Inches(10.12), Inches(4.18), width=Inches(1.96))
    qtb = s9.shapes.add_textbox(Inches(9.6), Inches(6.22), Inches(3.0), Inches(0.4))
    qp = qtb.text_frame.paragraphs[0]
    qp.alignment = PP_ALIGN.CENTER
    qr_run = qp.add_run()
    qr_run.text = "Scan to Open Live App"
    qr_run.font.name = "Calibri"
    qr_run.font.size = Pt(12.5)
    qr_run.font.bold = True
    qr_run.font.color.rgb = OBSIDIAN

    if output_path is None:
        output_path = PRESENTATION_DIR / "Presentation_Student_Performance.pptx"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"Saved Obsidian 9-slide presentation to {output_path}")
    return output_path


if __name__ == "__main__":
    generate_presentation()
