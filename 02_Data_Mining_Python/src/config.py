"""Central configuration, constants, course metadata, and attribute definitions."""

from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
PYTHON_ROOT = SRC_DIR.parent
PROJECT_ROOT = PYTHON_ROOT.parent
PRESENTATION_DIR = PROJECT_ROOT / "01_Presentation_and_Submission"
REPORTS_DIR = PRESENTATION_DIR / "Reports_and_Submission"
PROPOSAL_DIR = REPORTS_DIR
PROGRESS_REPORT_DIR = REPORTS_DIR
FINAL_REPORT_DIR = REPORTS_DIR
DATA_DIR = PYTHON_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
NOTEBOOKS_DIR = PYTHON_ROOT / "notebooks"
OUTPUTS_DIR = PYTHON_ROOT / "outputs"
FIGURES_DIR = OUTPUTS_DIR / "figures"
MODELS_DIR = OUTPUTS_DIR / "models"
METRICS_DIR = OUTPUTS_DIR / "metrics"
TEMPLATES_ARCHIVE_DIR = PROJECT_ROOT / "03_Course_Templates_Archive"

RANDOM_STATE = 42
PASS_THRESHOLD = 10

UCI_DATASET_URL = (
    "https://archive.ics.uci.edu/static/public/320/student+performance.zip"
)

COURSE_INFO = {
    "course_name_ar": "تنقيب البيانات / خطة جديدة",
    "course_name_en": "Data Mining",
    "course_code": "10014412611",
    "section": "1",
    "instructor_ar": "د. جواد الرواشدة",
    "instructor_en": "Dr. Jawad Al-Rawashdeh",
    "schedule_ar": "الأحد والثلاثاء (8:00 - 9:30)",
    "schedule_en": "Sunday & Tuesday (08:00 - 09:30)",
    "faculty_ar": "كلية تكنولوجيا المعلومات / علم الحاسوب",
    "faculty_en": "Faculty of Information Technology / Computer Science",
    "project_title_en": (
        "Student Academic Performance Prediction Using Educational Data Mining"
    ),
    "project_title_ar": (
        "التنبؤ بالأداء الأكاديمي للطلبة باستخدام تقنيات تنقيب البيانات التعليمية"
    ),
}

TEAM_MEMBERS = [
    {
        "idx": 1,
        "name_ar": "عمر ابراهيم محمد العتوم",
        "name_en": "Omar Ibrahim Mohammad Atoom",
        "student_id": "232414",
        "role_en": "Team Lead, Introduction/Problem/Objectives, KDD Methodology, Live Demo",
        "role_ar": "قائد الفريق، المقدمة والمشكلة والأهداف، منهجية KDD، والعرض الحي (Live Demo)",
        "slides": "Slides 1, 2, 3, 10, 16",
    },
    {
        "idx": 2,
        "name_ar": "علي حسن محمد عتوم",
        "name_en": "Ali Hasan Mohammad Atoom",
        "student_id": "242038",
        "role_en": "Literature Review, UCI Dataset Description, 33-Attribute Ch02 Taxonomy",
        "role_ar": "الدراسات السابقة، وصف بيانات UCI، وتصنيف الخصائص الـ 33 (Ch02)",
        "slides": "Slides 4, 5, 6",
    },
    {
        "idx": 3,
        "name_ar": "زيد عبدالكريم حسين الحراحشه",
        "name_en": "Zaid Abdelkarim Hussein Al-Harahsheh",
        "student_id": "230165",
        "role_en": "Data Cleaning & Integration, 1.5×IQR Outlier Detection, Feature Engineering",
        "role_ar": "التنظيف والدمج ومنع التسرب، كشف القيم الشاذة (1.5×IQR)، وهندسة الميزات",
        "slides": "Slides 5, 7",
    },
    {
        "idx": 4,
        "name_ar": "عباده عبدالله يوسف الراعوش",
        "name_en": "Obada Abdullah Yousef Al-Raoush",
        "student_id": "230762",
        "role_en": "EDA, Five-Number Summary & Descriptive Statistics, Visualizations",
        "role_ar": "التحليل الاستكشافي EDA، الإحصاءات الوصفية (Five-Number Summary)، والرسومات البيانية",
        "slides": "Slides 7, 8",
    },
    {
        "idx": 5,
        "name_ar": "عرفه نمر شاكر حلاوه",
        "name_en": "Arafa Nimer Shaker Halawah",
        "student_id": "221780",
        "role_en": "Classification Algorithms (Binary & 3-Tier), Dual-Scenario Comparison",
        "role_ar": "خوارزميات التصنيف (Binary & 3-Tier) ومقارنة السيناريو المبكر ومنتصف الفصل",
        "slides": "Slides 11, 12",
    },
    {
        "idx": 6,
        "name_ar": "شرحبيل جمال احمد علوان",
        "name_en": "Shurahbil Jamal Ahmad Alwan",
        "student_id": "231770",
        "role_en": "Regression Algorithms for G3, Evaluation Metrics, Feature Importance",
        "role_ar": "خوارزميات الانحدار (G3)، مقاييس التقييم، وأهمية الخصائص",
        "slides": "Slides 13, 14",
    },
    {
        "idx": 7,
        "name_ar": "كريم فوزي رشيد زريقات",
        "name_en": "Kareem Fawzi Rasheed Zureiqat",
        "student_id": "231583",
        "role_en": "K-Means Clustering, Association Rules, Mixed-Type Dissimilarity Ch02, Conclusion",
        "role_ar": "العنقدة (K-Means)، قواعد الارتباط، معادلة التشابه المختلطة Ch02، والخاتمة",
        "slides": "Slides 9, 15, 17",
    },
]

# Official 13 demographic/social key attributes documented in UCI student.txt
# used to identify students enrolled in both Mathematics and Portuguese courses.
SHARED_STUDENT_KEY_COLS = [
    "school",
    "sex",
    "age",
    "address",
    "famsize",
    "Pstatus",
    "Medu",
    "Fedu",
    "Mjob",
    "Fjob",
    "reason",
    "nursery",
    "internet",
]

RAW_FEATURE_COLS_32 = [
    "school", "sex", "age", "address", "famsize", "Pstatus",
    "Medu", "Fedu", "Mjob", "Fjob", "reason", "guardian",
    "traveltime", "studytime", "failures", "schoolsup", "famsup",
    "paid", "activities", "nursery", "higher", "internet", "romantic",
    "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences",
    "G1", "G2",
]

EARLY_RAW_FEATURE_COLS = [c for c in RAW_FEATURE_COLS_32 if c not in ("G1", "G2")]

NOMINAL_ATTRS = ["school", "Mjob", "Fjob", "reason", "guardian", "subject"]
SYMMETRIC_BINARY_ATTRS = ["sex", "address", "famsize", "Pstatus"]
ASYMMETRIC_BINARY_ATTRS = [
    "schoolsup", "famsup", "paid", "activities",
    "nursery", "higher", "internet", "romantic",
]
ORDINAL_ATTRS = [
    "Medu", "Fedu", "traveltime", "studytime", "famrel",
    "freetime", "goout", "Dalc", "Walc", "health",
]
NUMERIC_RATIO_ATTRS = ["age", "failures", "absences", "G1", "G2", "G3"]

THEME_COLORS = {
    "navy": "#1B365D",
    "teal": "#0D9488",
    "crimson": "#DC2626",
    "amber": "#D97706",
    "slate": "#475569",
    "light_bg": "#F8FAFC",
    "soft_blue": "#3B82F6",
    "purple": "#7C3AED",
}
