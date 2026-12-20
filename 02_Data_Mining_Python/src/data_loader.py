"""Load and integrate the UCI Student Performance datasets (Math & Portuguese)."""

from __future__ import annotations

# * ============================================================
# * Data Loader & Integration: تحميل ودمج بيانات UCI (1,044 سجل)
# * Combines Math (395) + Portuguese (649) and assigns student_group_id
# * to mark the 370 shared students and prevent train/test leakage.
# * ============================================================

import json
import zipfile
from pathlib import Path
from typing import Dict, Tuple

import pandas as pd

from config import (
    METRICS_DIR,
    PASS_THRESHOLD,
    PROCESSED_DATA_DIR,
    RAW_DATA_DIR,
    SHARED_STUDENT_KEY_COLS,
)


def extract_uci_archive(raw_dir: Path = RAW_DATA_DIR) -> None:
    """Extract student-mat.csv, student-por.csv, and student.txt from UCI zip."""
    outer_zip = raw_dir / "student+performance.zip"
    mat_csv = raw_dir / "student-mat.csv"
    por_csv = raw_dir / "student-por.csv"
    if mat_csv.exists() and por_csv.exists():
        return
    if not outer_zip.exists():
        raise FileNotFoundError(f"Missing UCI archive at {outer_zip}")

    with zipfile.ZipFile(outer_zip, "r") as zf:
        zf.extractall(raw_dir)

    nested_zip = raw_dir / "student.zip"
    if nested_zip.exists():
        with zipfile.ZipFile(nested_zip, "r") as nzf:
            nzf.extractall(raw_dir)


def load_raw_datasets(raw_dir: Path = RAW_DATA_DIR) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load Mathematics (395 rows) and Portuguese (649 rows) datasets."""
    extract_uci_archive(raw_dir)
    mat_path = raw_dir / "student-mat.csv"
    por_path = raw_dir / "student-por.csv"

    df_mat = pd.read_csv(mat_path, sep=";")
    df_por = pd.read_csv(por_path, sep=";")

    if list(df_mat.columns) != list(df_por.columns):
        raise ValueError("Schema mismatch between student-mat.csv and student-por.csv")
    return df_mat, df_por


def assign_risk_tier(g3: int) -> str:
    """Map final grade G3 (0-20) into 3 interpretable academic risk tiers."""
    if g3 < PASS_THRESHOLD:
        return "High Risk"
    if g3 <= 13:
        return "Medium Risk"
    return "Low Risk"


def integrate_datasets(
    df_mat: pd.DataFrame,
    df_por: pd.DataFrame,
    save_outputs: bool = True,
) -> Tuple[pd.DataFrame, Dict]:
    """Integrate Math and Portuguese records with group IDs to prevent data leakage."""
    mat = df_mat.copy()
    por = df_por.copy()
    mat["subject"] = "Math"
    por["subject"] = "Portuguese"

    # Build canonical demographic/social key for cross-subject student matching
    def make_key(df: pd.DataFrame) -> pd.Series:
        return df[SHARED_STUDENT_KEY_COLS].astype(str).agg("|".join, axis=1)

    mat_keys = make_key(mat)
    por_keys = make_key(por)

    # Disambiguate rare duplicate demographic keys within a single subject using cumcount
    mat_occ = mat.groupby(mat_keys).cumcount()
    por_occ = por.groupby(por_keys).cumcount()

    mat["_pair_key"] = mat_keys + "#" + mat_occ.astype(str)
    por["_pair_key"] = por_keys + "#" + por_occ.astype(str)

    shared_pair_keys = set(mat["_pair_key"]).intersection(set(por["_pair_key"]))

    combined = pd.concat([mat, por], ignore_index=True)
    # Assign integer group id per unique student entity across subjects
    unique_keys = sorted(combined["_pair_key"].unique())
    key_to_id = {k: f"STU_{idx:04d}" for idx, k in enumerate(unique_keys, start=1)}
    combined["student_group_id"] = combined["_pair_key"].map(key_to_id)
    combined["is_shared_student"] = combined["_pair_key"].isin(shared_pair_keys)
    combined = combined.drop(columns=["_pair_key"])

    # Target variables
    combined["passed"] = (combined["G3"] >= PASS_THRESHOLD).astype(int)
    combined["at_risk"] = (combined["G3"] < PASS_THRESHOLD).astype(int)
    combined["risk_tier"] = combined["G3"].apply(assign_risk_tier)

    summary = {
        "math_rows": int(len(df_mat)),
        "portuguese_rows": int(len(df_por)),
        "integrated_rows": int(len(combined)),
        "raw_attribute_count": int(df_mat.shape[1]),
        "unique_student_entities": int(combined["student_group_id"].nunique()),
        "shared_student_pairs": int(len(shared_pair_keys)),
        "shared_student_records": int(combined["is_shared_student"].sum()),
        "missing_values_total": int(combined.isna().sum().sum()),
        "pass_count": int(combined["passed"].sum()),
        "fail_at_risk_count": int(combined["at_risk"].sum()),
        "pass_rate_pct": round(float(combined["passed"].mean() * 100), 2),
        "fail_rate_pct": round(float(combined["at_risk"].mean() * 100), 2),
        "math_pass_rate_pct": round(float((df_mat["G3"] >= PASS_THRESHOLD).mean() * 100), 2),
        "portuguese_pass_rate_pct": round(float((df_por["G3"] >= PASS_THRESHOLD).mean() * 100), 2),
        "risk_tier_counts": combined["risk_tier"].value_counts().to_dict(),
    }

    if save_outputs:
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        combined.to_csv(PROCESSED_DATA_DIR / "students_integrated.csv", index=False)
        with open(METRICS_DIR / "data_integration_summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)

    return combined, summary


if __name__ == "__main__":
    df_m, df_p = load_raw_datasets()
    df_all, info = integrate_datasets(df_m, df_p)
    print(json.dumps(info, indent=2))
