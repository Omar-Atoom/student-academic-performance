"""Generate phone-friendly Arabic RTL Word (.docx) Step-by-Step playbooks for all 7 team members
with MUCH LARGER, ultra-readable Formula Boxes (General Formula + Arabic translation +
dedicated 2-column symbol definition table + worked example), real Obsidian Dark Glass UI screenshots,
interactive demo steps, and Omar's clean simplified 3-tool technical summary page."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import COURSE_INFO, FIGURES_DIR, PRESENTATION_DIR

OUT_DIR = PRESENTATION_DIR / "team_cards_word"
NAVY_HEX = "0F172A"
EMERALD_HEX = "059669"
BLUE_HEX = "1D4ED8"
SOFT_BG_HEX = "F8FAFC"
BLUE_BG_HEX = "EFF6FF"
BLUE_BORDER_HEX = "3B82F6"
SCRIPT_BG_HEX = "ECFDF5"
AMBER_BG_HEX = "FFFBEB"
LIVE_DEMO_URL = "https://student-academic-performance-hz87.onrender.com"

CARDS: List[Dict] = [
    {
        "idx": 1,
        "filename": "01_عمر_ابراهيم_العتوم_232414.docx",
        "name_ar": "عمر ابراهيم محمد العتوم",
        "name_en": "Omar Ibrahim Mohammad Atoom",
        "student_id": "232414",
        "tab_name": "Overview",
        "slides": "Slides 1, 2, 9",
        "formula_heading": "القانون العام لحساب النجاح الكلي",
        "intro": {
            "definition": "الواجهة الرئيسية التعريفية للمشروع قبل الدخول إلى التبويبات الـ 6 التفاعلية، وتعرض الصورة الكاملة والأرقام الأساسية وفريق العمل.",
            "goal": "تقديم المشروع للدكتور خلال دقيقة واحدة وقيادته مباشرةً إلى الأدوات الـ 6 التفاعلية عبر زر Start أو الشريط العائم.",
            "problem": "كثير من المعلمين والمرشدين يكتشفون تعثر الطالب متأخراً في نهاية الفصل بعد فوات فرصة المساعدة.",
            "solution": "منصة ويب ذكية موحّدة تكشف الطلاب المعرضين للرسوب (G3 < 10) مبكراً من اليوم الأول أو في منتصف الفصل وتعرض توصيات عملية.",
            "tools": "Next.js (React + Tailwind CSS + Recharts) + نتائج نماذج Python/scikit-learn على بيانات UCI (بدون قاعدة بيانات خارجية).",
        },
        "live_example": {
            "inputs": "على صفحة Overview، حرّك شريط «معاينة علامة النجاح السريعة» من 10 إلى 12 ثم اضغط زر «ابدأ / Start».",
            "output": "تتحدث نسبة النجاح الكلية فوراً على البطاقة أمام الدكتور، ثم يفتح النظام التبويبات الـ 6 التفاعلية لتبدأ رحلة الفريق.",
        },
        "idea": (
            "صفحة Overview هي الواجهة الرئيسية التعريفية للمشروع قبل الدخول إلى التبويبات الـ 6 التفاعلية: "
            "تعرض فكرة المشروع والمشكلة التي يحلها، الأرقام الـ 4 الأساسية، معاينة تفاعلية لعلامة النجاح، شبكة الأقسام الـ 6 وزر «ابدأ / Start»، "
            "وفي آخر الصفحة يظهر فريق العمل بالإنجليزي بشكل مرتب. كما أنك المرجع الوحيد لأي سؤال تقني عن الأدوات الثلاث المستخدمة."
        ),
        "images": [
            ("dark_00_landing.png", "صورة الواجهة الرئيسية (Overview Landing — Obsidian Dark Glass)")
        ],
        "steps": [
            (
                "الخطوة 1 — افتح الصفحة الرئيسية (Overview)",
                f"افتح الموقع الحي ({LIVE_DEMO_URL}). ستظهر لك مباشرة واجهة Overview التعريفية الفخمة بدون أي إشعارات تقنية زائدة، مع شريط معاينة سريعة لعلامة النجاح.",
            ),
            (
                "الخطوة 2 — اشرح فكرة المشروع والأرقام الـ 4",
                "اقرأ صندوق «فكرة المشروع وأهدافه»: كثير من المعلمين يلاحظون ضعف الطالب متأخراً، فبنّينا موقعاً يكشف المعرضين للرسوب (G3 أقل من 10 من 20) في بداية الفصل أو منتصفه. "
                "بعدها أشّر على البطاقات الأربع: عدد الطلاب (1,044)، نسبة النجاح (77.97%)، دقة الفحص المبكر (78.9%)، دقة منتصف الفصل (90.6%).",
            ),
            (
                "الخطوة 3 — اضغط زر «ابدأ / Start» للدخول للتبويبات الـ 6",
                "بيّن شبكة الأقسام الـ 6 التفاعلية والشريط العائم على يمين الشاشة (Floating Dock)، ثم اضغط زر Start وسلّم الدور لعلي للبدء من تبويبة «البيانات والمواد».",
            ),
        ],
        "general_formula": "Pass Rate (%) = (N_pass / N_total) × 100   |   Pass if G3 ≥ 10",
        "arabic_formula": "نسبة النجاح (%) = (عدد الطلاب الناجحين ÷ العدد الكلي للطلاب) × 100",
        "symbols": [
            ("G3", "العلامة النهائية للطالب من 20"),
            ("10", "علامة النجاح المعتمدة في المشروع (أقل منها يحتاج مساعدة)"),
            ("N_pass", "عدد الطلاب الناجحين الذين علامتهم G3 ≥ 10 (814 طالباً)"),
            ("N_total", "العدد الكلي لسجلات الطلاب في البيانات (1,044 طالباً)"),
            ("Pass Rate", "نسبة النجاح الكلية كنسبة مئوية (%)"),
        ],
        "example": "(814 ÷ 1,044) × 100 = 77.97% ≈ 78% نجاح (و 22% يعني 230 طالباً يحتاجون مساعدة).",
        "qas": [
            ("ما هي المشكلة التي يحلها المشروع؟", "تأخر اكتشاف الطالب المتعثر؛ موقعنا يكشفه مبكراً قبل نهاية الفصل."),
            ("لماذا فصلتم Overview عن التبويبات الـ 6؟", "لتكون واجهة تعريفية نظيفة تقود الدكتور إلى كل أداة تفاعلية عبر زر Start أو الـ Floating Dock."),
            ("هل المشروع يحتاج قاعدة بيانات خارجية؟", "لا؛ كل الأرقام والنماذج المدرّبة مدمجة داخل الموقع لتعمل الحسابات فوراً بدون تعقيد أو خوادم إضافية."),
        ],
        "tech_stack_page": True,
    },
    {
        "idx": 2,
        "filename": "02_علي_حسن_عتوم_242038.docx",
        "name_ar": "علي حسن محمد عتوم",
        "name_en": "Ali Hasan Mohammad Atoom",
        "student_id": "242038",
        "tab_name": "البيانات والمواد (/Subjects)",
        "slides": "Slide 3",
        "formula_heading": "القانون العام لحساب نسبة نجاح المادة",
        "intro": {
            "definition": "تبويبة استعراض ومقارنة بيانات المادتين (الرياضيات Math والبرتغالية Portuguese) مع جدول الـ 33 خاصية من بيانات UCI.",
            "goal": "تمكين الدكتور من مقارنة توزيع العلامات النهائية (G3) واختبار أثر تغيير علامة النجاح على كل مادة بشكل مستقل.",
            "problem": "تختلف صعوبة المواد بشكل كبير؛ دمجها في متوسط واحد يخفي أن الرياضيات أعلى رسوباً من البرتغالية.",
            "solution": "مربعات اختيار (Checkboxes) لكل مادة مع شريطين منفصلين لعلامة النجاح يحدّثان الرسم والعدّاد ونسبة النجاح فوراً مع تصدير CSV.",
            "tools": "UCI Student Performance Dataset (1,044 سجلاً، 0 قيم مفقودة) + Python (pandas) + Next.js & Recharts.",
        },
        "live_example": {
            "inputs": "فعّل Checkbox مادة Math فقط (وألغِ Portuguese)، ثم حرّك شريط علامة نجاح الرياضيات من 10 إلى 12؛ بعدها أعد تفعيل Portuguese.",
            "output": "يتحرك خط النجاح على الرسم فوراً وتنخفض نسبة نجاح الرياضيات، ثم تظهر المقارنة المباشرة: Math 67.1% مقابل Portuguese 84.6% عند علامة 10.",
        },
        "idea": (
            "تبويبة «البيانات والمواد» أصبحت الآن تفاعلية بالكامل: يمكن للدكتور اختيار المادة من Checkboxes "
            "(Math أو Portuguese) وتحريك شريط «علامة النجاح» ليرى عدد الناجحين والنسبة المئوية وخط النجاح تتغير فوراً، مع زر لتنزيل جدول التوزيع كملف CSV."
        ),
        "images": [
            ("dark_01_subjects.png", "صورة تبويبة البيانات والمواد التفاعلية (Checkboxes + مؤشر علامة النجاح)")
        ],
        "steps": [
            (
                "الخطوة 1 — ادخل إلى «البيانات والمواد»",
                "من الشريط العلوي أو من بطاقة /Subjects في Overview أو من الأيقونة الزرقاء بالـ Dock، افتح تبويبة «البيانات والمواد».",
            ),
            (
                "الخطوة 2 — جرّب Checkboxes المادة قدام الدكتور",
                "أولاً تظهر المادتان معاً (1,044 طالباً، 0 قيم مفقودة، نسبة نجاح 78%). ألغِ تحديد «البرتغالية» لتبقى «الرياضيات Math» فقط: «شوف دكتور، في الرياضيات نسبة النجاح 67.1% فقط». ثم بدّل للبرتغالية لتظهر 84.6%.",
            ),
            (
                "الخطوة 3 — حرّك مؤشر علامة النجاح + ميزة التنزيل CSV",
                "حرّك شريط Pass Mark من 10 إلى 12 مثلاً وقل: «الخط الأحمر يتحرك فوراً على الرسم ويعاد حساب نسبة النجاح آلياً». ثم أشّر على زر «تنزيل جدول التوزيع CSV» والقسم المطوي لجدول الـ 33 خاصية.",
            ),
            (
                "الخطوة 4 — جملة التسليم للزميل التالي",
                "«هكذا استعرضنا البيانات وتفاعلنا مع المادتين. الآن عباده سيجرّب معنا محاكي أسباب الرسوب».",
            ),
        ],
        "general_formula": "Subject Pass Rate (%) = (N_pass(s, t) / N(s)) × 100",
        "arabic_formula": "نسبة نجاح المادة (%) = (عدد الطلاب الحاصلين على t فأكثر في المادة ÷ إجمالي طلاب المادة) × 100",
        "symbols": [
            ("s", "المادة الدراسية المختارة من الـ Checkbox (Math أو Portuguese)"),
            ("t", "علامة النجاح التي يختارها المستخدم من الشريط التفاعلي (الافتراضي 10)"),
            ("N_pass(s, t)", "عدد طلاب المادة الذين حققوا علامة G3 ≥ t"),
            ("N(s)", "إجمالي عدد طلاب المادة المختارة (395 أو 649 أو 1,044)"),
        ],
        "example": "عند t = 10 ← الرياضيات: (265 ÷ 395) × 100 = 67.1%   |   البرتغالية: (549 ÷ 649) × 100 = 84.6%.",
        "qas": [
            ("هل يوجد قيم مفقودة في ملف UCI؟", "لا، البيانات كاملة تماماً (0 قيم مفقودة و 33 خاصية)."),
            ("ماذا يحدث إذا رفعنا علامة النجاح إلى 12؟", "تتحرك علامة Pass(12) على الرسم وتنخفض نسبة النجاح تلقائياً."),
            ("أي مادة أصعب؟", "الرياضيات (67.1% نجاح مقابل 84.6% في البرتغالية)."),
        ],
    },
    {
        "idx": 3,
        "filename": "03_عباده_عبدالله_الراعوش_230762.docx",
        "name_ar": "عباده عبدالله يوسف الراعوش",
        "name_en": "Obada Abdullah Yousef Al-Raoush",
        "student_id": "230762",
        "tab_name": "أسباب الرسوب (/RiskFactors)",
        "slides": "Slide 4",
        "formula_heading": "القانون العام لنسبة الرسوب ومعدل العلامة",
        "intro": {
            "definition": "محاكي تحليلي تفاعلي يكشف العوامل الأكثر ارتباطاً بالرسوب (الرسوب السابق، ساعات الدراسة، والرغبة الجامعية).",
            "goal": "إثبات أهم أسباب التعثر بالأرقام والرسوم الحية بدلاً من الاكتفاء بشرح نظري جامد.",
            "problem": "يصعب على المرشد معرفة أي عامل هو الأخطر بين عشرات الخصائص لتوجيه وقت الدعم للطالب الأشد حاجة.",
            "solution": "أزرار تفاعلية تضيء العمود المطابق فوراً على الرسمين وتعرض بطاقات الحقائق الـ 3 الأساسية (15.0%، 48.3%، 67%–70%).",
            "tools": "تحليل إحصائي وتجمعات بيانات عبر Python (pandas) على 1,044 سجلاً + رسوم Recharts التفاعلية وتصدير CSV.",
        },
        "live_example": {
            "inputs": "اضغط زر «الرسوب السابق = 1»، ثم اختر ساعات الدراسة «>10h»، وبدّل Checkbox «يخطط للجامعة» من «نعم» إلى «لا».",
            "output": "يضيء العمود المطابق فوراً على الرسمين ويُظهر قفزة نسبة الرسوب من 15.0% (عند 0 رسوب) إلى 48.3%، مع الفجوة الواضحة في معدل G3 بسبب الطموح الجامعي.",
        },
        "idea": (
            "تبويبة «أسباب الرسوب» الآن عبارة عن محاكي تفاعلي: تغيّر عدد مرات الرسوب السابق (0–3)، ساعات الدراسة، "
            "وCheckbox التخطيط للجامعة فيضيء العمود المطابق فوراً على الرسمين وتظهر نسبة الرسوب ومعدل العلامة المتوقعة!"
        ),
        "images": [
            ("dark_02_reasons.png", "صورة تبويبة أسباب الرسوب (محاكي تفاعلي يضيء الأعمدة مباشرة)")
        ],
        "steps": [
            (
                "الخطوة 1 — افتح «أسباب الرسوب»",
                "اضغط على التبويبة ذات اللون الوردي «أسباب الرسوب» أو أيقونة المثلث بالـ Dock.",
            ),
            (
                "الخطوة 2 — جرّب أزرار الرسوب السابق قدام الدكتور",
                "اضغط زر «0» ← تضيء نسبة الرسوب 15.0% فقط. بعدين اضغط زر «1» ← تقفز إلى 48.3%! ثم زر «3» ← تصل إلى 70.0%!",
            ),
            (
                "الخطوة 3 — بدّل ساعات الدراسة و Checkbox الجامعة",
                "اضغط زر >10h وبدّل Checkbox «يخطط للجامعة» من نعم إلى لا لتظهر مباشرة فجوة المعدل على العمود المضيء. كما يمكنك تنزيل النتائج عبر زر CSV.",
            ),
            (
                "الخطوة 4 — جملة التسليم للزميل التالي",
                "«بهذا أثبتنا بالأرقام والتفاعل أثر الرسوب السابق والدراسة. الآن عرفه سيجرّب حاسبة الفحص المبكر».",
            ),
        ],
        "general_formula": "Fail Rate(c) = (N_fail(c) / N(c)) × 100   |   Mean G3 = (Σ G3_i) / n",
        "arabic_formula": "نسبة الرسوب بالفئة = (عدد الراسبين ÷ عدد طلاب الفئة) × 100   |   معدل العلامة = مجموع العلامات ÷ عدد الطلاب",
        "symbols": [
            ("c", "فئة عدد مرات الرسوب السابق (0، 1، 2، 3)"),
            ("N_fail(c)", "عدد الطلاب الذين رسبوا (G3 < 10) داخل الفئة c"),
            ("N(c)", "العدد الكلي للطلاب داخل الفئة c"),
            ("Σ G3_i", "مجموع العلامات النهائية لكل الطلاب في المجموعة المختارة"),
            ("n", "عدد الطلاب الذين حُسب لهم المعدل"),
        ],
        "example": "0 رسوب سابق: 15.0% رسوب  ←  1 رسوب سابق: 48.3%  ←  3 مرات رسوب سابق: 70.0%.",
        "qas": [
            ("ما هو أقوى عامل مرتبط بالرسوب؟", "وجود رسوب سابق (يرفع الخطر أكثر من 3 أضعاف عند رسوب واحد فقط)."),
            ("هل يفرق التخطيط للجامعة؟", "نعم، في كل مستويات الدراسة يرتفع معدل العلامة بوضوح لمن يخطط للجامعة."),
            ("كيف يتفاعل الدكتور مع هذه الشاشة؟", "بالنقر على 0–3 ومستوى الدراسة و Checkbox الجامعة لمشاهدة القيم والأعمدة تتحدث مباشرة."),
        ],
    },
    {
        "idx": 4,
        "filename": "04_عرفه_نمر_حلاوه_221780.docx",
        "name_ar": "عرفه نمر شاكر حلاوه",
        "name_en": "Arafa Nimer Shaker Halawah",
        "student_id": "221780",
        "tab_name": "الفحص المبكر (/EarlyCheck)",
        "slides": "Slide 5",
        "formula_heading": "القانون العام لحساب احتمال الرسوب (بداية الفصل)",
        "intro": {
            "definition": "حاسبة إنذار مبكر تعمل من اليوم الأول للفصل الدراسي بدون الحاجة لأي علامات امتحانات (لا G1 ولا G2).",
            "goal": "تمكين المرشد الأكاديمي من اكتشاف الطالب المعرّض للخطر قبل أول اختبار وتقديم خطة تدخل فورية.",
            "problem": "معظم أنظمة التنبؤ تعتمد على علامات سابقة غير متوفرة في بداية الفصل مما يؤخر اكتشاف الضعف.",
            "solution": "نموذج انحدار لوجستي وRidge يتوقع نسبة الخطر وعلامة G3 من 7 مدخلات سلوكية فقط مع توصيات عربية وتقرير CSV.",
            "tools": "Python (scikit-learn: Logistic Regression & Ridge) + محرك تنبؤ فوري داخل Next.js (ml.ts) مع عدّادات دائرية.",
        },
        "live_example": {
            "inputs": "اختر المادة Math، العمر 18، الدراسة 1، الرسوب السابق 2، الغياب 16، يخطط للجامعة «لا» (أو اضغط «طالب يحتاج مساعدة») ثم اضغط «احسب النتيجة الآن».",
            "output": "تقفز الدوائر الزجاجية فوراً إلى خطر رسوب 98.0% وعلامة متوقعة 5.6/20 باللون الأحمر، مع توصيات عربية عملية وزر «تنزيل تقرير الطالب CSV».",
        },
        "idea": (
            "حاسبة بداية الفصل التفاعلية (بدون أي علامات امتحانات G1 أو G2) تعطي المرشد توقعاً فورياً للعلامة النهائية ونسبة الخطر وتوصيات عربية جاهزة، "
            "مع إمكانية تنزيل تقرير الطالب الفردي كملف CSV."
        ),
        "images": [
            ("dark_03_early.png", "صورة تبويبة الفحص المبكر (BorderBeam + دوائر الخطر والعلامة)")
        ],
        "steps": [
            (
                "الخطوة 1 — افتح «الفحص المبكر»",
                "اضغط التبويبة الكهرمانية «الفحص المبكر» أو أيقونة الهدف بالـ Dock.",
            ),
            (
                "الخطوة 2 — وضّح أنها لبداية الفصل فقط (بدون G1 و G2)",
                "أشّر على الحقول الـ 7 (المادة، العمر، ساعات الدراسة، الرسوب السابق، الغياب، الجامعة، الدعم) وقل: «هذه الشاشة تعمل من اليوم الأول قبل أي امتحان».",
            ),
            (
                "الخطوة 3 — اضغط زر «طالب يحتاج مساعدة» ثم «طالب متفوق»",
                "شاهد الدوائر الزجاجية تقفز فوراً: طالب يحتاج مساعدة ← خطر 98% وعلامة 5.6/20 مع نصائح عربية. طالب متفوق ← وضع ممتاز أخضر! ثم أشّر على زر «تنزيل تقرير الطالب CSV».",
            ),
            (
                "الخطوة 4 — جملة التسليم للزميل التالي",
                "«دقة الفحص المبكر هي حوالي 79%. الآن زيد سيجرّب حاسبة الغيابات الشاذة IQR».",
            ),
        ],
        "general_formula": "P(Fail) = 1 / (1 + e^(−z))   ,   z = b + w1·x1 + w2·x2 + ... + wk·xk",
        "arabic_formula": "احتمال الرسوب = 1 ÷ (1 + العدد النيبيري e مرفوعاً لسالب مجموع النقاط الموزونة للطالب)",
        "symbols": [
            ("P(Fail)", "احتمال الرسوب بين 0 و 1 (يُضرب بـ 100 ليظهر كنسبة %)"),
            ("e", "العدد النيبيري الثابت ≈ 2.718"),
            ("z", "مجموع النقاط الموزونة لجميع مدخلات الطالب"),
            ("x1 .. xk", "خصائص الطالب (الغياب، الرسوب السابق، ساعات الدراسة...)"),
            ("w1 .. wk", "وزن كل خاصية (موجب يرفع الخطر، سالب يخفضه)"),
            ("b", "الثابت الأساسي للمعادلة (Intercept)"),
        ],
        "example": "طالب غيابه 16 يوماً وعنده رسوبان سابقان ودراسته قليلة ← يرتفع z فتصل نسبة الخطر إلى 98.0%.",
        "qas": [
            ("هل تحتاج هذه الشاشة لعلامات G1 و G2؟", "لا، هذا هو الفحص المبكر ويعمل قبل الامتحانات."),
            ("هل يمكن حفظ أو تنزيل نتيجة الطالب؟", "نعم، يمكن تنزيل تقرير الطالب مباشرةً كملف CSV بضغطة زر."),
            ("ما هي موثوقية بداية الفصل؟", "حوالي 78.9% (~79%) رغم غياب علامات الامتحانات."),
        ],
    },
    {
        "idx": 5,
        "filename": "05_زيد_عبدالكريم_الحراحشه_230165.docx",
        "name_ar": "زيد عبدالكريم حسين الحراحشه",
        "name_en": "Zaid Abdelkarim Hussein Al-Harahsheh",
        "student_id": "230165",
        "tab_name": "الغيابات والجودة (/QualityIQR)",
        "slides": "Slide 6",
        "formula_heading": "القانون العام لكشف الغيابات الشاذة (قاعدة Tukey IQR)",
        "intro": {
            "definition": "تبويبة فحص جودة البيانات ومنع تسربها وكشف حالات الغياب الشاذة باستخدام قاعدة Tukey IQR الإحصائية.",
            "goal": "إثبات نظافة البيانات وعدالة تقييم النماذج، وتوفير أداة فحص فورية لغياب أي طالب أو ملف CSV كامل.",
            "problem": "وجود 370 طالباً مشتركاً بين المادتين قد يسبب تسرب بيانات (Data Leakage)، كما أن حذف الغيابات العالية يضيع أهم مؤشرات الخطر.",
            "solution": "فصل الطلاب المشتركين بـ GroupShuffleSplit (0 تداخل)، والإبقاء على الـ 54 حالة غياب عالٍ كإنذارات مع حاسبة IQR تفاعلية ورفع CSV.",
            "tools": "Python (pandas + scikit-learn GroupShuffleSplit) + حاسبة Tukey IQR تفاعلية داخل Next.js + قارئ CSV.",
        },
        "live_example": {
            "inputs": "اترك Q1 = 0 وQ3 = 6 والمعامل 1.5× (الحد = 15 يوماً). أدخل «18» في خانة «أيام غياب طالب للاختبار»، ثم غيّرها إلى «10».",
            "output": "عند 18 يظهر فوراً تنبيه «إنذار غياب شاذ (فوق 15 يوماً)»، وعند 10 يتحول فوراً إلى «ضمن النطاق الطبيعي» أمام الدكتور.",
        },
        "idea": (
            "تبويبة «الغيابات والجودة» تضم الآن حاسبة IQR تفاعلية بالكامل: تعدّل Q1 و Q3 ومعامل Tukey (1.5× أو 3.0×) "
            "وتدخل أيام غياب أي طالب لتعرف فوراً هل هو طبيعي أم إنذار غياب عالٍ، مع إمكانية رفع ملف غياب CSV لفحصه مباشرةً!"
        ),
        "images": [
            ("dark_04_absences.png", "صورة تبويبة الغيابات والجودة (حاسبة IQR التفاعلية + فحص CSV)")
        ],
        "steps": [
            (
                "الخطوة 1 — افتح «الغيابات والجودة»",
                "اضغط التبويبة البنفسجية «الغيابات والجودة» أو أيقونة الدرع بالـ Dock.",
            ),
            (
                "الخطوة 2 — اختبر طالبًا داخل الحاسبة التفاعلية",
                "اترك Q1=0 و Q3=6 و المعامل 1.5× ← الحد الأعلى = 15 يوماً. غيّر خانة «أيام غياب طالب للاختبار» من 18 (إنذار غياب شاذ!) إلى 10 (ضمن الحد الطبيعي!). جرّب أيضاً تبديل المعامل إلى 3.0× (الحد يصبح 24 يوماً).",
            ),
            (
                "الخطوة 3 — اشرح منع التسرب + ميزة رفع ملف غياب CSV",
                "أشّر على بطاقة فصل الـ 370 طالباً المشتركين (0 تداخل بين التدريب والاختبار) وعدد الـ 54 حالة غياب عالٍ المحفوظة. كما يمكنك رفع أي ملف CSV فيه عمود absences أو تنزيل تقرير IQR.",
            ),
            (
                "الخطوة 4 — جملة التسليم للزميل التالي",
                "«هكذا تأكدنا من عدالة وجودة البيانات. الآن كريم سيشرح مصنّف مجموعات الطلبة التفاعلي».",
            ),
        ],
        "general_formula": "IQR = Q3 − Q1   |   Upper Fence = Q3 + k × IQR",
        "arabic_formula": "المدى الربعي = الربيع الثالث − الربيع الأول   |   الحد الأعلى الطبيعي = الربيع الثالث + (المعامل k × المدى الربعي)",
        "symbols": [
            ("Q1", "الربيع الأول: 25% من الطلاب أقل منه (للغياب = 0)"),
            ("Q3", "الربيع الثالث: 75% من الطلاب أقل منه (للغياب = 6)"),
            ("IQR", "المدى الربعي = الفرق بين Q3 و Q1 (يساوي 6 أيام)"),
            ("k", "معامل قاعدة Tukey: 1.5× للحالات الشاذة أو 3.0× للحالات المتطرفة جداً"),
            ("Upper Fence", "الحد الأقصى الطبيعي؛ فوقه يُصنّف الغياب كإنذار خطر"),
        ],
        "example": "IQR = 6 − 0 = 6  ←  الحد الطبيعي = 6 + (1.5 × 6) = 15 يوماً  ←  54 طالباً فوق 15 يوماً أبقيناهم كإنذار.",
        "qas": [
            ("لماذا أبقينا الـ 54 حالة غياب عالٍ ولم نحذفها؟", "لأنها غيابات حقيقية تدل على خطر الرسوب، وليست أخطاء إدخال."),
            ("لماذا فصلنا الـ 370 طالباً المشتركين؟", "لمنع تسرب البيانات وضمان 0 تداخل بين التدريب والاختبار."),
            ("كيف يتغير الحد عند اختيار 3.0×؟", "يصبح 6 + (3 × 6) = 24 يوماً للكشف عن الحالات المتطرفة جداً فقط."),
        ],
    },
    {
        "idx": 6,
        "filename": "06_كريم_فوزي_زريقات_231583.docx",
        "name_ar": "كريم فوزي رشيد زريقات",
        "name_en": "Kareem Fawzi Rasheed Zureiqat",
        "student_id": "231583",
        "tab_name": "مجموعات الطلبة (/StudentGroups)",
        "slides": "Slide 7",
        "formula_heading": "القانون العام لتجميع الطلبة ومضاعف الخطر",
        "intro": {
            "definition": "تبويبة التصنيف غير الموجّه (Clustering) التي تقسّم الطلبة إلى 4 مجموعات واضحة وتعرض أقوى قواعد الترابط للخطر.",
            "goal": "تحويل 1,044 طالباً إلى 4 أنماط مفهومة تربوياً مع اكتشاف التركيبات التي تضاعف احتمال الرسوب.",
            "problem": "التعامل مع كل طالب كرقم منفصل يصعّب تصميم برامج دعم جماعية موجّهة لكل فئة.",
            "solution": "خوارزمية K-Means بـ 4 مجموعات مع مصنّف مسافة إقليدية حي وفلتر Min Lift لقواعد Apriori وإمكانية تنزيل القواعد CSV.",
            "tools": "Python (scikit-learn K-Means & PCA + Apriori Lift) + مصنّف تفاعلي وفلاتر داخل Next.js & Recharts.",
        },
        "live_example": {
            "inputs": "في مصنّف K-Means الحي اضبط: الدراسة = 1، الرسوب السابق = 2، الغياب = 16، G3 = 6. بعدها غيّر الرسوب = 0 والعلامة G3 = 15، ثم حرّك Min Lift إلى 2.0.",
            "output": "تضيء أولاً «المجموعة 4: الخطر العالي (رسوب 77.3%)» بأقصر مسافة إقليدية، ثم ينتقل الطالب فوراً إلى «المجموعة 1: المتفوقون»، ويظهر نمط (رياضيات + رسوب سابق = 2.84×).",
        },
        "idea": (
            "تبويبة «مجموعات الطلبة» تضم مصنّف K-Means تفاعلياً: حرّك قيم أي طالب (الدراسة، الرسوب، الغياب، العلامة) "
            "فيحسب المسافة الإقليدية فوراً ويضيء المجموعة الأقرب من الـ 4، مع فلاتر تفاعلية (Min Lift و Checkboxes) لجدول أنماط الخطر!"
        ),
        "images": [
            ("dark_05_groups.png", "صورة تبويبة مجموعات الطلبة (مصنّف K-Means التفاعلي + فلاتر الأنماط)")
        ],
        "steps": [
            (
                "الخطوة 1 — افتح «مجموعات الطلبة»",
                "اضغط التبويبة الزرقاء «مجموعات الطلبة» أو أيقونة الطبقات بالـ Dock.",
            ),
            (
                "الخطوة 2 — جرّب مصنّف K-Means قدام الدكتور",
                "حرّك شريط «الرسوب السابق» إلى 2 والعلامة G3 إلى 6 ← تضيء مباشرة «المجموعة 4: الخطر العالي» (رسوب 77.3%!). ثم ارفع العلامة إلى 15 وصفّر الرسوب ← ينتقل الطالب فوراً إلى «المجموعة 1: المتفوقون».",
            ),
            (
                "الخطوة 3 — فلتر جدول أنماط الخطر + تنزيل CSV",
                "فعّل Checkbox «رسوب سابق فقط» أو «الرياضيات فقط» وحرّك شريط Min Lift لترى أقوى نمط (رسوب سابق + رياضيات = 2.84× مضاعف خطر)، مع زر تنزيل القواعد CSV.",
            ),
            (
                "الخطوة 4 — جملة التسليم للزميل التالي",
                "«بهذا قسّمنا المدرسة لـ 4 مجموعات واضحة. الآن شرحبيل يختم بتبويبة منتصف الفصل و CSV».",
            ),
        ],
        "general_formula": "d(x, c) = √( Σ (x_i − c_i)² )   |   Lift(A → B) = Confidence(A → B) / P(B)",
        "arabic_formula": "المسافة للمجموعة = الجذر التربيعي لمجموع مربعات الفروق   |   مضاعف الخطر = نسبة الرسوب في النمط ÷ النسبة العامة",
        "symbols": [
            ("x_i", "قيمة خاصية الطالب (الدراسة، الرسوب، الغياب، G3)"),
            ("c_i", "متوسط تلك الخاصية في مركز المجموعة (Centroid)"),
            ("d(x, c)", "المسافة الإقليدية بين الطالب والمجموعة (الأقصر = المجموعة الأقرب)"),
            ("Confidence", "نسبة حدوث الرسوب داخل النمط (62.6% لرسوب سابق + رياضيات)"),
            ("P(B)", "نسبة الرسوب العامة بين كل الطلاب (22.0%)"),
            ("Lift", "كم ضعف يزيد احتمال الرسوب مقارنة بالطالب العادي"),
        ],
        "example": "مضاعف الخطر لنمط (رسوب سابق + رياضيات) = 62.6% ÷ 22.0% ≈ 2.84× (قرابة 3 أضعاف الخطر العادي!).",
        "qas": [
            ("ما هي أخطر مجموعة بين الأربع؟", "المجموعة 4 (97 طالباً): معدل علامتهم 6.0 ورسوبهم 77.3%."),
            ("كيف يقرر الموقع المجموعة الأقرب للطالب؟", "بحساب المسافة الإقليدية d(x,c) إلى مراكز المجموعات الأربع واختيار الأقصر."),
            ("ماذا يعني Lift = 2.84×؟", "يعني أن احتمال الرسوب يقارب ثلاثة أضعاف النسبة العامة."),
        ],
    },
    {
        "idx": 7,
        "filename": "07_شرحبيل_جمال_علوان_231770.docx",
        "name_ar": "شرحبيل جمال احمد علوان",
        "name_en": "Shurahbil Jamal Ahmad Alwan",
        "student_id": "231770",
        "tab_name": "منتصف الفصل و CSV (/MidtermCSV)",
        "slides": "Slide 8",
        "formula_heading": "القانون العام لمتوسط الخطأ MAE ودقة منتصف الفصل",
        "intro": {
            "definition": "تبويبة التنبؤ عالية الدقة بعد توفر علامتي الفترتين G1 وG2، مع مختبر حساب الخطأ MAE وأداة فحص صف كامل بملف CSV.",
            "goal": "إظهار أقوى أداء للمشروع (دقة 90.6% وخطأ أقل من علامة واحدة من 20) وإثبات جاهزية النظام للاستخدام المدرسي الفعلي.",
            "problem": "إدخال الطلاب واحداً تلو الآخر غير عملي للمعلم الذي يدير عشرات أو مئات الطلبة في منتصف الفصل.",
            "solution": "تنبؤ دقيق بوجود G1/G2 + مختبر حي يحسب |الحقيقية − المتوقعة| + فحص دفعة CSV كاملة خلال ثانية واحدة مع تحميل النتائج.",
            "tools": "Python (scikit-learn: 5 نماذج تصنيف و5 نماذج انحدار) + Next.js API (/api/batch & /api/predict) + Recharts.",
        },
        "live_example": {
            "inputs": "أدخل G1 = 14 وG2 = 15 واضغط «احسب بمنتصف الفصل». في مربع MAE أدخل العلامة الحقيقية «15»، ثم اضغط زر «فحص 25 طالب تجريبي».",
            "output": "يتوقع النموذج G3 = 15.6/20، ويحسب المختبر فوراً |15 − 15.6| = 0.6 مقارنة بمتوسط خطأ النموذج 0.90، ثم يفحص 25 طالباً دفعة واحدة ويكشف 12 طالباً يحتاجون مساعدة.",
        },
        "idea": (
            "تبويبة «منتصف الفصل و CSV» تعرض أقوى نتائج المشروع (دقة 90.6% وخطأ 0.90 علامة من 20) "
            "مع مختبر تفاعلي لحساب خطأ |الحقيقية − المتوقعة|، وأداة فحص صف كامل عبر CSV بضغطة زر!"
        ),
        "images": [
            ("dark_06_midterm.png", "صورة تبويبة منتصف الفصل و CSV (BorderBeam + مختبر MAE + فحص 25 طالب)")
        ],
        "steps": [
            (
                "الخطوة 1 — افتح «منتصف الفصل و CSV»",
                "اضغط التبويبة الخضراء «منتصف الفصل و CSV» أو أيقونة الجدول بالـ Dock.",
            ),
            (
                "الخطوة 2 — جرّب حاسبة G1 و G2 + مختبر الخطأ MAE",
                "أدخل G1=14 و G2=15 واضغط «احسب بمنتصف الفصل» ← تظهر G3 المتوقعة 15.6/20. في المربع الأخضر بجانبها أدخل «العلامة الحقيقية 15» ليرى الدكتور حساب |15 − 15.6| = 0.6 مقارنة بمتوسط خطأ النموذج 0.90!",
            ),
            (
                "الخطوة 3 — اضغط «فحص 25 طالب تجريبي» في قسم CSV",
                "داخل البطاقة ذات الإطار المضيء (BorderBeam)، اضغط زر «فحص 25 طالب تجريبي» ← يعرض الجدول فوراً 12 طالباً يحتاجون مساعدة من أصل 25 مع زر لتحميل النتائج أو رفع أي ملف CSV.",
            ),
            (
                "الخطوة 4 — جملة التسليم لعمر",
                "«بهذا نختم التبويبات الـ 6، وأسلّم المايك لعمر للخلاصة النهائية والإجابة عن أي سؤال».",
            ),
        ],
        "general_formula": "MAE = (1 / n) × Σ |y_i − ŷ_i|   |   Accuracy (%) = (Correct / Total) × 100",
        "arabic_formula": "متوسط الخطأ المطلق = مجموع القيمة المطلقة للفرق بين العلامة الحقيقية والمتوقعة ÷ عدد الطلاب",
        "symbols": [
            ("MAE", "متوسط الخطأ المطلق بالعلامات من 20 (كلما قلّ كان التوقع أدق)"),
            ("n", "عدد طلاب مجموعة الاختبار (214 طالباً)"),
            ("y_i", "العلامة النهائية الحقيقية للطالب"),
            ("ŷ_i", "العلامة النهائية المتوقعة من النموذج"),
            ("| ... |", "القيمة المطلقة لإزالة الإشارة السالبة"),
            ("Accuracy", "نسبة التوقعات الصحيحة (ناجح / راسب) من إجمالي الطلاب"),
        ],
        "example": "بمنتصف الفصل (مع G1 و G2): MAE = 0.90 علامة من 20 (أقل من علامة واحدة!) ودقة التصنيف ≈ 90.6%.",
        "qas": [
            ("لماذا قفزت الدقة من 79% إلى 91%؟", "بسبب إضافة علامتي الفترتين الأولى والثانية (G1 و G2) وهما أقرب مؤشر للعلامة النهائية."),
            ("ماذا يعني خطأ 0.90 من 20؟", "في المتوسط يبعد توقعنا عن العلامة الحقيقية بأقل من علامة واحدة فقط."),
            ("ما فائدة فحص الـ CSV؟", "فحص صف كامل خلال ثانية واحدة وتنزيل النتائج بدلاً من إدخال كل طالب يدوياً."),
        ],
    },
]

TECH_STACK_ITEMS: List[Tuple[str, str, str]] = [
    (
        "1. تحليل البيانات وتدريب النماذج (Data Mining & ML)",
        "Python (pandas, scikit-learn)  +  UCI Student Performance Dataset",
        "دورها: تنظيف 1,044 سجلاً، فصل الـ 370 طالباً المشتركين، كشف الـ 54 غياباً عالياً، وتدريب نماذج التوقع والتصنيف وتصدير نتائجها للموقع.",
    ),
    (
        "2. الموقع التفاعلي والرسوم (Web App)",
        "Next.js (React + Tailwind CSS + Recharts)",
        "دورها: واجهة عربية تفاعلية (Overview + 6 تبويبات) تحسب النتائج والـ CSV محلياً وفورياً عبر API Routes مدمجة دون الحاجة لقاعدة بيانات أو خوادم منفصلة.",
    ),
    (
        "3. النشر الحي (Hosting)",
        "Render (24/7 + UptimeRobot)",
        f"دورها: استضافة الموقع الحي على رابط دائم يعمل على كل الهواتف (Android وiOS) بدون VPN:\n{LIVE_DEMO_URL}",
    ),
]


def _set_rtl_para(p, align=WD_ALIGN_PARAGRAPH.RIGHT) -> None:
    p.alignment = align
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        pPr.append(OxmlElement("w:bidi"))


def _add_rtl_run(p, text: str, bold: bool = False, size_pt: float = 12, color_hex: str = "0F172A"):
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


def _add_ltr_run(p, text: str, bold: bool = True, size_pt: float = 13.5, color_hex: str = "0F172A"):
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Consolas"
    r.font.size = Pt(size_pt)
    r.font.color.rgb = RGBColor.from_string(color_hex)
    return r


def _set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_borders(cell, color_hex: str = "CBD5E1", sz: str = "8") -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(borders)


def _set_cell_margins(cell, top=125, bottom=125, left=160, right=160) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _spacer(doc: Document, pts: float = 8) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(pts)


def _configure_doc() -> Document:
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.5)
        sec.bottom_margin = Inches(0.5)
        sec.left_margin = Inches(0.55)
        sec.right_margin = Inches(0.55)
    return doc


def _add_banner(doc: Document, title: str, subtitle: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    c = tbl.rows[0].cells[0]
    c.width = Inches(7.4)
    _set_cell_bg(c, NAVY_HEX)
    _set_cell_margins(c, top=135, bottom=135, left=165, right=165)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    _set_rtl_para(p)
    _add_rtl_run(p, title, bold=True, size_pt=16, color_hex="FFFFFF")
    p2 = c.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    _set_rtl_para(p2)
    _add_rtl_run(p2, subtitle, bold=False, size_pt=10.5, color_hex="CBD5E1")
    _spacer(doc, 8)


def _add_box(doc: Document, heading: str, body: str, bg_hex: str, border_hex: str, heading_color: str = NAVY_HEX, body_size: float = 11.5) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    c = tbl.rows[0].cells[0]
    c.width = Inches(7.4)
    _set_cell_bg(c, bg_hex)
    _set_cell_borders(c, color_hex=border_hex, sz="8")
    _set_cell_margins(c, top=115, bottom=115, left=155, right=155)
    ph = c.paragraphs[0]
    ph.paragraph_format.space_after = Pt(4)
    _set_rtl_para(ph)
    _add_rtl_run(ph, heading, bold=True, size_pt=12.5, color_hex=heading_color)
    for line in body.split("\n"):
        pb = c.add_paragraph()
        pb.paragraph_format.space_after = Pt(3)
        pb.paragraph_format.line_spacing = 1.32
        _set_rtl_para(pb)
        _add_rtl_run(pb, line, bold=False, size_pt=body_size, color_hex="1E293B")
    _spacer(doc, 7)


def _add_large_formula_section(doc: Document, card: Dict) -> None:
    """EXTRA LARGE, crystal-clear Formula Box + dedicated 2-column Symbol Table for mobile reading."""
    doc.add_page_break()

    # Big header banner for the formula page
    hdr = doc.add_table(rows=1, cols=1)
    hdr.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    hc = hdr.rows[0].cells[0]
    hc.width = Inches(7.4)
    _set_cell_bg(hc, BLUE_HEX)
    _set_cell_margins(hc, top=140, bottom=140, left=170, right=170)
    hp = hc.paragraphs[0]
    hp.paragraph_format.space_after = Pt(2)
    _set_rtl_para(hp)
    _add_rtl_run(hp, card["formula_heading"], bold=True, size_pt=15.5, color_hex="FFFFFF")
    hsub = hc.add_paragraph()
    hsub.paragraph_format.space_after = Pt(0)
    _set_rtl_para(hsub)
    _add_rtl_run(hsub, f"{card['name_ar']} ({card['student_id']})  •  {card['tab_name']}", bold=False, size_pt=10.5, color_hex="DBEAFE")
    _spacer(doc, 10)

    # 1. General Formula in a spacious white bordered box
    f1 = doc.add_table(rows=1, cols=1)
    f1.alignment = WD_TABLE_ALIGNMENT.CENTER
    f1._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    c1 = f1.rows[0].cells[0]
    c1.width = Inches(7.4)
    _set_cell_bg(c1, BLUE_BG_HEX)
    _set_cell_borders(c1, color_hex=BLUE_BORDER_HEX, sz="12")
    _set_cell_margins(c1, top=160, bottom=160, left=180, right=180)
    p1l = c1.paragraphs[0]
    p1l.paragraph_format.space_after = Pt(8)
    _set_rtl_para(p1l)
    _add_rtl_run(p1l, "1) الصيغة العامة للقانون (General Formula):", bold=True, size_pt=13, color_hex=BLUE_HEX)
    p1v = c1.add_paragraph()
    p1v.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1v.paragraph_format.space_before = Pt(4)
    p1v.paragraph_format.space_after = Pt(4)
    _add_ltr_run(p1v, card["general_formula"], bold=True, size_pt=13.5, color_hex="0F172A")
    _spacer(doc, 10)

    # 2. Arabic Translation in a large spacious box
    f2 = doc.add_table(rows=1, cols=1)
    f2.alignment = WD_TABLE_ALIGNMENT.CENTER
    f2._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    c2 = f2.rows[0].cells[0]
    c2.width = Inches(7.4)
    _set_cell_bg(c2, "FFFFFF")
    _set_cell_borders(c2, color_hex=BLUE_BORDER_HEX, sz="10")
    _set_cell_margins(c2, top=150, bottom=150, left=180, right=180)
    p2l = c2.paragraphs[0]
    p2l.paragraph_format.space_after = Pt(6)
    _set_rtl_para(p2l)
    _add_rtl_run(p2l, "2) تعريب القانون بالعربي:", bold=True, size_pt=13, color_hex=BLUE_HEX)
    p2v = c2.add_paragraph()
    p2v.paragraph_format.line_spacing = 1.4
    p2v.paragraph_format.space_after = Pt(0)
    _set_rtl_para(p2v)
    _add_rtl_run(p2v, card["arabic_formula"], bold=True, size_pt=13, color_hex="0F172A")
    _spacer(doc, 10)

    # 3. Dedicated 2-column Symbol Definition Table
    pl = doc.add_paragraph()
    pl.paragraph_format.space_after = Pt(5)
    _set_rtl_para(pl)
    _add_rtl_run(pl, "3) تعريف كل رمز وعنصر في القانون:", bold=True, size_pt=13, color_hex=NAVY_HEX)

    st = doc.add_table(rows=1 + len(card["symbols"]), cols=2)
    st.alignment = WD_TABLE_ALIGNMENT.CENTER
    st._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    widths = [Inches(1.85), Inches(5.55)]
    for ci, htext in enumerate(["الرمز", "التعريف الواضح"]):
        cell = st.rows[0].cells[ci]
        cell.width = widths[ci]
        _set_cell_bg(cell, NAVY_HEX)
        _set_cell_borders(cell, NAVY_HEX, sz="8")
        _set_cell_margins(cell, top=105, bottom=105, left=130, right=130)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        _set_rtl_para(p, WD_ALIGN_PARAGRAPH.CENTER if ci == 0 else WD_ALIGN_PARAGRAPH.RIGHT)
        _add_rtl_run(p, htext, bold=True, size_pt=12, color_hex="FFFFFF")

    for ri, (sym, meaning) in enumerate(card["symbols"]):
        cs = st.rows[ri + 1].cells[0]
        cs.width = widths[0]
        _set_cell_bg(cs, BLUE_BG_HEX)
        _set_cell_borders(cs, "93C5FD", sz="8")
        _set_cell_margins(cs, top=105, bottom=105, left=120, right=120)
        ps = cs.paragraphs[0]
        ps.alignment = WD_ALIGN_PARAGRAPH.CENTER
        ps.paragraph_format.space_after = Pt(0)
        _add_ltr_run(ps, sym, bold=True, size_pt=12, color_hex=BLUE_HEX)

        cm = st.rows[ri + 1].cells[1]
        cm.width = widths[1]
        _set_cell_bg(cm, "FFFFFF" if ri % 2 == 0 else SOFT_BG_HEX)
        _set_cell_borders(cm, "CBD5E1", sz="8")
        _set_cell_margins(cm, top=105, bottom=105, left=140, right=140)
        pm = cm.paragraphs[0]
        pm.paragraph_format.space_after = Pt(0)
        pm.paragraph_format.line_spacing = 1.25
        _set_rtl_para(pm)
        _add_rtl_run(pm, meaning, bold=False, size_pt=11.5, color_hex="1E293B")
    _spacer(doc, 10)

    # 4. Worked example
    _add_box(
        doc,
        "4) مثال تطبيقي بالأرقام الحقيقية من المشروع:",
        card["example"],
        SCRIPT_BG_HEX,
        "6EE7B7",
        EMERALD_HEX,
        body_size=12,
    )


def _add_tech_stack_page(doc: Document) -> None:
    doc.add_page_break()
    _add_banner(
        doc,
        "الملخص التقني المبسّط (3 أدوات فقط)",
        "صفحة مستقلة ومرتّبة بدون تعقيد — مرجع عمر للرد على أي سؤال تقني",
    )

    for title, tools, role in TECH_STACK_ITEMS:
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
        c = tbl.rows[0].cells[0]
        c.width = Inches(7.4)
        _set_cell_bg(c, SOFT_BG_HEX)
        _set_cell_borders(c, color_hex="CBD5E1", sz="8")
        _set_cell_margins(c, top=120, bottom=120, left=165, right=165)

        pt = c.paragraphs[0]
        pt.paragraph_format.space_after = Pt(4)
        _set_rtl_para(pt)
        _add_rtl_run(pt, title, bold=True, size_pt=12.5, color_hex=NAVY_HEX)

        ptools = c.add_paragraph()
        ptools.paragraph_format.space_after = Pt(5)
        ptools.paragraph_format.line_spacing = 1.25
        _set_rtl_para(ptools)
        _add_rtl_run(ptools, "الأدوات: ", bold=True, size_pt=11.2, color_hex=EMERALD_HEX)
        _add_rtl_run(ptools, tools, bold=True, size_pt=11.2, color_hex="0F172A")

        prole = c.add_paragraph()
        prole.paragraph_format.space_after = Pt(0)
        prole.paragraph_format.line_spacing = 1.35
        _set_rtl_para(prole)
        _add_rtl_run(prole, role, bold=False, size_pt=11.2, color_hex="334155")
        _spacer(doc, 10)


def _add_intro_table(doc: Document, intro: Dict[str, str]) -> None:
    rows_spec = [
        ("تعريف الجزئية", intro["definition"]),
        ("الهدف", intro["goal"]),
        ("المشكلة", intro["problem"]),
        ("الحل", intro["solution"]),
        ("ماذا تستخدم", intro["tools"]),
    ]
    ph = doc.add_paragraph()
    ph.paragraph_format.space_before = Pt(2)
    ph.paragraph_format.space_after = Pt(4)
    _set_rtl_para(ph)
    _add_rtl_run(ph, "مقدمة وتعريف الجزئية:", bold=True, size_pt=12.8, color_hex=NAVY_HEX)

    tbl = doc.add_table(rows=len(rows_spec), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    widths = [Inches(1.65), Inches(5.75)]
    for ri, (label, text) in enumerate(rows_spec):
        cl = tbl.rows[ri].cells[0]
        cl.width = widths[0]
        _set_cell_bg(cl, SCRIPT_BG_HEX if ri % 2 == 0 else BLUE_BG_HEX)
        _set_cell_borders(cl, "94A3B8", sz="6")
        _set_cell_margins(cl, top=85, bottom=85, left=105, right=105)
        pl = cl.paragraphs[0]
        pl.paragraph_format.space_after = Pt(0)
        _set_rtl_para(pl)
        _add_rtl_run(pl, label, bold=True, size_pt=11, color_hex=NAVY_HEX)

        cr = tbl.rows[ri].cells[1]
        cr.width = widths[1]
        _set_cell_bg(cr, "FFFFFF" if ri % 2 == 0 else SOFT_BG_HEX)
        _set_cell_borders(cr, "CBD5E1", sz="6")
        _set_cell_margins(cr, top=85, bottom=85, left=120, right=120)
        pr = cr.paragraphs[0]
        pr.paragraph_format.space_after = Pt(0)
        pr.paragraph_format.line_spacing = 1.28
        _set_rtl_para(pr)
        _add_rtl_run(pr, text, bold=False, size_pt=11, color_hex="1E293B")
    _spacer(doc, 8)


def _add_card_content(doc: Document, card: Dict) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    c = tbl.rows[0].cells[0]
    c.width = Inches(7.4)
    _set_cell_bg(c, EMERALD_HEX)
    _set_cell_margins(c, top=120, bottom=120, left=165, right=165)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    _set_rtl_para(p)
    _add_rtl_run(p, f"الطالب {card['idx']} من 7: {card['name_ar']} ({card['student_id']})", bold=True, size_pt=14.5, color_hex="FFFFFF")
    ps = c.add_paragraph()
    ps.paragraph_format.space_after = Pt(0)
    _set_rtl_para(ps)
    _add_rtl_run(ps, f"{card['tab_name']}   |   {card['slides']}", bold=True, size_pt=11, color_hex="ECFDF5")
    _spacer(doc, 8)

    if card.get("intro"):
        _add_intro_table(doc, card["intro"])

    _add_box(doc, "ملخص سريع تقوله في البداية:", card["idea"], SCRIPT_BG_HEX, "6EE7B7", EMERALD_HEX, body_size=11.4)

    for fig_name, caption in card["images"]:
        fig_path = FIGURES_DIR / fig_name
        if fig_path.exists():
            pi = doc.add_paragraph()
            pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pi.paragraph_format.space_before = Pt(3)
            pi.paragraph_format.space_after = Pt(2)
            pi.add_run().add_picture(str(fig_path), width=Inches(6.6))
            pc = doc.add_paragraph()
            pc.paragraph_format.space_after = Pt(8)
            _set_rtl_para(pc, align=WD_ALIGN_PARAGRAPH.CENTER)
            _add_rtl_run(pc, caption, bold=True, size_pt=10, color_hex="475569")

    if card.get("live_example"):
        ex = card["live_example"]
        _add_box(
            doc,
            "التطبيق العملي التفاعلي — مثال تدخله بنفسك أمام الدكتور:",
            f"• المدخلات التي تدخلها مباشرةً في الشاشة: {ex['inputs']}\n• النتيجة الفورية التي تظهر للدكتور: {ex['output']}",
            BLUE_BG_HEX,
            BLUE_BORDER_HEX,
            BLUE_HEX,
            body_size=11.3,
        )

    p_sh = doc.add_paragraph()
    p_sh.paragraph_format.space_before = Pt(4)
    p_sh.paragraph_format.space_after = Pt(5)
    _set_rtl_para(p_sh)
    _add_rtl_run(p_sh, "خطوات الشرح والتفاعل (Step-by-Step للموبايل):", bold=True, size_pt=13, color_hex=NAVY_HEX)

    for step_title, step_body in card["steps"]:
        _add_box(doc, step_title, step_body, SOFT_BG_HEX, "CBD5E1", NAVY_HEX, body_size=11.5)

    p_qh = doc.add_paragraph()
    p_qh.paragraph_format.space_before = Pt(3)
    p_qh.paragraph_format.space_after = Pt(4)
    _set_rtl_para(p_qh)
    _add_rtl_run(p_qh, "أسئلة متوقعة وإجاباتها القصيرة:", bold=True, size_pt=12.5, color_hex=NAVY_HEX)

    for idx, (q, a) in enumerate(card["qas"]):
        _add_box(
            doc,
            f"س{idx + 1}: {q}",
            f"الجواب: {a}",
            AMBER_BG_HEX if idx % 2 == 0 else SOFT_BG_HEX,
            "FCD34D" if idx % 2 == 0 else "CBD5E1",
            "92400E" if idx % 2 == 0 else NAVY_HEX,
            body_size=11.2,
        )

    # Extra-large dedicated Formula Page (NO static formulas crammed on the website!)
    _add_large_formula_section(doc, card)

    if card.get("tech_stack_page"):
        _add_tech_stack_page(doc)


def _generate_quick_map_doc() -> Path:
    doc = _configure_doc()
    _add_banner(
        doc,
        "خريطة المناقشة السريعة — Overview + 6 تبويبات تفاعلية",
        f"{COURSE_INFO['course_name_ar']} ({COURSE_INFO['course_code']}) — الشعبة {COURSE_INFO['section']} | {COURSE_INFO['instructor_ar']} | {LIVE_DEMO_URL}",
    )
    t = doc.add_table(rows=1 + len(CARDS), cols=4)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t._tbl.tblPr.append(OxmlElement("w:bidiVisual"))
    widths = [Inches(0.45), Inches(1.65), Inches(2.0), Inches(3.3)]
    for i, h in enumerate(["#", "الطالب والرقم", "القسم في الموقع", "القانون العام وتعريبه"]):
        cell = t.rows[0].cells[i]
        cell.width = widths[i]
        _set_cell_bg(cell, NAVY_HEX)
        _set_cell_borders(cell, NAVY_HEX)
        _set_cell_margins(cell, top=90, bottom=90, left=85, right=85)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        _set_rtl_para(p, WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.RIGHT)
        _add_rtl_run(p, h, bold=True, size_pt=10.5, color_hex="FFFFFF")

    for idx, c in enumerate(CARDS):
        vals = [str(c["idx"]), f"{c['name_ar']}\n({c['student_id']})", c["tab_name"], f"{c['formula_heading']}\n{c['general_formula']}\n{c['arabic_formula']}"]
        for ci, val in enumerate(vals):
            cell = t.rows[idx + 1].cells[ci]
            cell.width = widths[ci]
            _set_cell_bg(cell, "FFFFFF" if idx % 2 == 0 else SOFT_BG_HEX)
            _set_cell_borders(cell, "CBD5E1")
            _set_cell_margins(cell, top=90, bottom=90, left=90, right=90)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.25
            _set_rtl_para(p, WD_ALIGN_PARAGRAPH.CENTER if ci == 0 else WD_ALIGN_PARAGRAPH.RIGHT)
            _add_rtl_run(p, val, bold=(ci == 1), size_pt=9.6, color_hex="0F172A" if ci < 3 else BLUE_HEX)

    out_path = OUT_DIR / "00_خريطة_المناقشة_السريعة_للفريق.docx"
    doc.save(str(out_path))
    return out_path


def generate_all_word_cards() -> List[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.docx"):
        old.unlink()

    generated: List[Path] = []
    generated.append(_generate_quick_map_doc())

    full_doc = _configure_doc()
    _add_banner(
        full_doc,
        "الدليل الكامل لأدوار الفريق (Obsidian UI + خطوات الموبايل + صفحات القوانين المكبّرة)",
        f"{COURSE_INFO['course_name_ar']} ({COURSE_INFO['course_code']}) | {COURSE_INFO['instructor_ar']} | {LIVE_DEMO_URL}",
    )
    for idx, c in enumerate(CARDS):
        if idx > 0:
            full_doc.add_page_break()
        _add_card_content(full_doc, c)
    combined_path = OUT_DIR / "دليل_أدوار_المناقشة_الكامل_للفريق.docx"
    full_doc.save(str(combined_path))
    generated.append(combined_path)

    for c in CARDS:
        ind_doc = _configure_doc()
        _add_banner(
            ind_doc,
            f"دليل المناقشة الشخصي (Step-by-Step) — {c['name_ar']}",
            f"{c['tab_name']}  |  {COURSE_INFO['instructor_ar']}  |  {LIVE_DEMO_URL}",
        )
        _add_card_content(ind_doc, c)
        p_out = OUT_DIR / c["filename"]
        ind_doc.save(str(p_out))
        generated.append(p_out)

    return generated


if __name__ == "__main__":
    files = generate_all_word_cards()
    print(f"Generated {len(files)} upgraded Word files in {OUT_DIR}:")
    for f in files:
        print(" -", f.name)
