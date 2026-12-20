"""Leakage-free feature engineering, group-aware train/test splitting, and preprocessing."""

from __future__ import annotations

# * ============================================================
# * Preprocessing & Leakage Guard: هندسة الخصائص ومنع تسرب البيانات
# * Builds Early/Midterm features + GroupShuffleSplit (no overlap
# * between train & test across the 370 shared students) + Scaler/OHE.
# * ============================================================

from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from config import EARLY_RAW_FEATURE_COLS, RANDOM_STATE, RAW_FEATURE_COLS_32


def engineer_features(
    df: pd.DataFrame,
    include_midterm_grades: bool = False,
) -> pd.DataFrame:
    """Create domain-driven features while strictly guarding against G1/G2 leakage."""
    base_cols = list(RAW_FEATURE_COLS_32 if include_midterm_grades else EARLY_RAW_FEATURE_COLS)
    if "subject" in df.columns:
        base_cols.append("subject")

    X = df[base_cols].copy()

    # Early-warning leak-free engineered features (fixed thresholds, fold-independent)
    X["parent_edu_avg"] = (X["Medu"] + X["Fedu"]) / 2.0
    X["alcohol_avg"] = (X["Dalc"] + X["Walc"]) / 2.0
    X["has_prior_failures"] = (X["failures"] > 0).astype(int)
    X["high_absences"] = (X["absences"] >= 10).astype(int)
    X["support_count"] = (
        (X["schoolsup"].astype(str).str.lower() == "yes").astype(int)
        + (X["famsup"].astype(str).str.lower() == "yes").astype(int)
        + (X["paid"].astype(str).str.lower() == "yes").astype(int)
    )
    X["study_to_goout_ratio"] = X["studytime"] / (X["goout"] + 1.0)

    if include_midterm_grades:
        X["avg_prior_grade"] = (X["G1"] + X["G2"]) / 2.0
        X["grade_trend"] = X["G2"] - X["G1"]
        X["has_zero_prior"] = ((X["G1"] == 0) | (X["G2"] == 0)).astype(int)

    return X


def create_group_train_test_split(
    df: pd.DataFrame,
    test_size: float = 0.20,
    random_state: int = RANDOM_STATE,
) -> Tuple[np.ndarray, np.ndarray]:
    """Split integrated dataset by student_group_id so paired students never span train/test."""
    if "student_group_id" not in df.columns:
        raise KeyError("Expected 'student_group_id' column for group-aware splitting.")

    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_idx, test_idx = next(splitter.split(df, df["at_risk"], groups=df["student_group_id"]))

    train_groups = set(df.iloc[train_idx]["student_group_id"])
    test_groups = set(df.iloc[test_idx]["student_group_id"])
    overlap = train_groups.intersection(test_groups)
    if overlap:
        raise AssertionError(f"Group leakage detected: {len(overlap)} overlapping groups!")

    return train_idx, test_idx


def build_preprocessor(X_df: pd.DataFrame) -> ColumnTransformer:
    """Build scikit-learn ColumnTransformer for numeric scaling and categorical OHE."""
    numeric_cols: List[str] = X_df.select_dtypes(include=[np.number, "bool"]).columns.tolist()
    categorical_cols: List[str] = [c for c in X_df.columns if c not in numeric_cols]

    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, numeric_cols),
            ("cat", categorical_pipe, categorical_cols),
        ],
        remainder="drop",
        verbose_feature_names_out=True,
    )


def map_encoded_feature_to_base(encoded_name: str) -> str:
    """Aggregate ColumnTransformer OHE feature names back to original attribute names."""
    if encoded_name.startswith("num__"):
        return encoded_name[len("num__"):]
    if encoded_name.startswith("cat__"):
        raw = encoded_name[len("cat__"):]
        # OHE uses <col>_<category>; match longest known column prefix if underscore exists
        return raw.rsplit("_", 1)[0]
    return encoded_name
