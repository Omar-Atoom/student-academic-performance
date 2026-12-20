# Student Academic Performance Prediction (UCI Data Mining Project)

**Course:** Data Mining (`10014412611`, Section `1`) — *Faculty of Information Technology / Computer Science*  
**Instructor:** Dr. Jawad Al-Rawashdeh (`د. جواد الرواشدة`) | Sun & Tue 08:00–09:30  
**Textbook Grounding:** Han, Kamber & Pei — *Data Mining: Concepts and Techniques* (3rd ed.)

---

## Team Members (7)
1. **Omar Ibrahim Mohammad Atoom** (`232414`) — Team Lead, Problem & KDD Methodology, Live Demo
2. **Ali Hasan Mohammad Atoom** (`242038`) — Literature Review, UCI Dataset, 33-Attribute Ch02 Taxonomy
3. **Zaid Abdelkarim Hussein Al-Harahsheh** (`230165`) — Integration, Leakage-Free Splitting, `1.5×IQR` Outliers, Feature Engineering
4. **Obada Abdullah Yousef Al-Raoush** (`230762`) — EDA, Descriptive Stats, Five-Number Summary, Visualizations
5. **Arafa Nimer Shaker Halawah** (`221780`) — Dual-Scenario Classification (Binary & 3-Tier)
6. **Shurahbil Jamal Ahmad Alwan** (`231770`) — Regression (`G3` 0–20), Evaluation Metrics, Feature Importance
7. **Kareem Fawzi Rasheed Zureiqat** (`231583`) — K-Means Personas, Apriori Association Rules, Ch02 Mixed Dissimilarity, Conclusion

---

## Project Structure (4 Clean Folders)

- `01_Presentation_and_Submission/` — Everything needed for the defense & submission:
  - `Presentation_Student_Performance.pptx` — 9-slide Obsidian deck
  - `Team_Roles_and_Defense_Guide.md` — Team defense roles & flow
  - `CODE_GUIDE_FOR_DOCTOR.md` — Side-by-side VS Code guide for explaining the code
  - `team_cards_word/` — 9 phone-friendly RTL `.docx` team playbooks
  - `Reports_and_Submission/` — Official final reports, Week 8 progress report, and filled M1 proposal
- `02_Data_Mining_Python/` — Complete Python Data Mining pipeline:
  - `data/` — Raw UCI files (`student-mat.csv`, `student-por.csv`) & processed CSVs
  - `src/` — Modular Python pipeline, theory stats, ML training, and doc/slide generators
  - `notebooks/` — Executed 8-step KDD walkthrough (`Student_Performance_KDD_Walkthrough.ipynb`)
  - `outputs/` — 14 300-DPI PNG figures, live UI screenshots, saved `.joblib` models, and metrics
- `frontend/` — Interactive Next.js (`React` + `Tailwind CSS` + `Recharts`) web application deployed live on Render (`https://student-academic-performance-hz87.onrender.com`)
- `03_Course_Templates_Archive/` — Original blank university templates, sample report, and course guidelines (`guide project/`)

---

## Quick Start

```powershell
# 1. Run full KDD pipeline (data integration, Ch02 stats, Dual-Scenario models, K-Means, Apriori, 14 figures)
.\.venv\Scripts\python.exe 02_Data_Mining_Python\src\run_pipeline.py

# 2. Run automated unit tests (Ch02 formulas, leakage prevention, saved model checks)
.\.venv\Scripts\python.exe -m unittest 02_Data_Mining_Python\src\test_theory_and_pipeline.py -v

# 3. Run the interactive Next.js web app locally (live URL: https://student-academic-performance-hz87.onrender.com)
cd frontend; npm install; npm run dev
```
