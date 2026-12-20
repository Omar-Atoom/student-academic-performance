"""Automated unit tests verifying Ch02 course theory, leakage prevention, and saved models."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ch03_ch04_theory import (
    assess_rule,
    chi_square_from_contingency,
    compute_best_binary_gini,
    compute_entropy,
    compute_gain_ratio,
    compute_information_gain,
    decimal_scaling_normalize,
    min_max_normalize,
    z_score_normalize,
)
from config import METRICS_DIR, MODELS_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR
from course_theory_stats import (
    build_attribute_taxonomy,
    compute_descriptive_statistics,
    compute_mixed_dissimilarity_matrix,
    detect_iqr_outliers,
)
from data_loader import integrate_datasets, load_raw_datasets
from preprocessing import create_group_train_test_split, engineer_features


class TestDataMiningProject(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.df_mat, cls.df_por = load_raw_datasets(RAW_DATA_DIR)
        cls.df_all, cls.summary = integrate_datasets(cls.df_mat, cls.df_por, save_outputs=False)

    def test_raw_and_integrated_shapes(self) -> None:
        self.assertEqual(len(self.df_mat), 395)
        self.assertEqual(len(self.df_por), 649)
        self.assertEqual(len(self.df_all), 1044)
        self.assertEqual(int(self.df_all.isna().sum().sum()), 0)
        self.assertGreaterEqual(self.summary["shared_student_pairs"], 370)

    def test_zero_group_leakage_in_split(self) -> None:
        tr_idx, te_idx = create_group_train_test_split(self.df_all, test_size=0.20)
        tr_groups = set(self.df_all.iloc[tr_idx]["student_group_id"])
        te_groups = set(self.df_all.iloc[te_idx]["student_group_id"])
        self.assertEqual(len(tr_groups.intersection(te_groups)), 0)

    def test_scenario_a_strictly_excludes_grades(self) -> None:
        X_early = engineer_features(self.df_all, include_midterm_grades=False)
        forbidden = {"G1", "G2", "G3", "avg_prior_grade", "grade_trend", "has_zero_prior"}
        self.assertTrue(forbidden.isdisjoint(set(X_early.columns)))

    def test_taxonomy_covers_33_raw_plus_subject(self) -> None:
        tax = build_attribute_taxonomy(save_outputs=False)
        self.assertEqual(len(tax), 34)
        raw_33 = set(self.df_mat.columns)
        self.assertTrue(raw_33.issubset(set(tax["attribute"])))

    def test_five_number_summary_and_iqr_fences(self) -> None:
        synth = pd.DataFrame({"x": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 50]})
        desc = compute_descriptive_statistics(synth, cols=["x"], save_outputs=False)
        row = desc.iloc[0]
        self.assertEqual(row["min"], 1.0)
        self.assertEqual(row["median"], 6.0)
        self.assertEqual(row["max"], 50.0)
        self.assertEqual(row["Q1"], 3.5)
        self.assertEqual(row["Q3"], 8.5)
        self.assertEqual(row["IQR"], 5.0)

        out_df, _ = detect_iqr_outliers(synth, cols=["x"], save_outputs=False)
        self.assertEqual(int(out_df.iloc[0]["outlier_count_1_5x"]), 1)

    def test_mixed_type_dissimilarity_exact_ch02_formula(self) -> None:
        # Hand-verified 3-row mixed-type example (row 0 vs row 1):
        # nominal: A vs B -> d=1, delta=1
        # symmetric_binary: F vs F -> d=0, delta=1
        # asymmetric_binary: no vs no -> 0-0 ignored (delta=0)
        # ordinal (3 levels 1,2,3): 1 vs 3 -> |0 - 1| = 1, delta=1
        # numeric (range 10..20): 10 vs 15 -> |10-15|/10 = 0.5, delta=1
        # Expected d(0,1) = (1 + 0 + 1 + 0.5) / 4 = 2.5 / 4 = 0.625
        toy = pd.DataFrame(
            {
                "nom": ["A", "B", "C"],
                "sym": ["F", "F", "M"],
                "asym": ["no", "no", "yes"],
                "ord": [1, 3, 2],
                "num": [10.0, 15.0, 20.0],
            }
        )
        spec = {
            "nom": "nominal",
            "sym": "symmetric_binary",
            "asym": "asymmetric_binary",
            "ord": "ordinal",
            "num": "numeric",
        }
        mat = compute_mixed_dissimilarity_matrix(toy, feature_spec=spec)
        self.assertAlmostEqual(float(mat[0, 0]), 0.0, places=6)
        self.assertAlmostEqual(float(mat[0, 1]), 0.625, places=6)
        self.assertAlmostEqual(float(mat[1, 0]), 0.625, places=6)

        # Also check on 15 real rows for symmetry, zero diagonal, and [0, 1] range
        real_mat = compute_mixed_dissimilarity_matrix(self.df_all.head(15), reference_df=self.df_all)
        self.assertTrue(np.allclose(real_mat, real_mat.T))
        self.assertTrue(np.allclose(np.diag(real_mat), 0.0))
        self.assertTrue(np.all((real_mat >= 0.0) & (real_mat <= 1.0)))

    def test_saved_models_predict_valid_outputs(self) -> None:
        sample_df = self.df_all.head(3)
        X_a = engineer_features(sample_df, include_midterm_grades=False)
        X_b = engineer_features(sample_df, include_midterm_grades=True)

        clf_a = joblib.load(MODELS_DIR / "scenario_a_binary_best.joblib")
        reg_a = joblib.load(MODELS_DIR / "scenario_a_regressor_best.joblib")
        clf_b = joblib.load(MODELS_DIR / "scenario_b_binary_best.joblib")
        reg_b = joblib.load(MODELS_DIR / "scenario_b_regressor_best.joblib")

        probs_a = clf_a.predict_proba(X_a)[:, 1]
        preds_a = reg_a.predict(X_a)
        probs_b = clf_b.predict_proba(X_b)[:, 1]
        preds_b = reg_b.predict(X_b)

        self.assertEqual(len(probs_a), 3)
        self.assertTrue(np.all((probs_a >= 0.0) & (probs_a <= 1.0)))
        self.assertTrue(np.all((probs_b >= 0.0) & (probs_b <= 1.0)))
        self.assertTrue(np.all((preds_a >= 0.0) & (preds_a <= 20.0)))
        self.assertTrue(np.all((preds_b >= -2.0) & (preds_b <= 22.0)))
        self.assertTrue((PROCESSED_DATA_DIR / "students_integrated.csv").exists())

    def test_ch03_chi_square_and_normalization_exact_slide_examples(self) -> None:
        # Ch. 3 Slide 17: contingency table [[250, 200], [50, 1000]] -> chi2 = 507.9365, df = 1
        chi_res = chi_square_from_contingency(np.array([[250, 200], [50, 1000]]))
        self.assertEqual(chi_res["dof"], 1)
        self.assertAlmostEqual(chi_res["chi2_stat"], 507.9365, places=2)

        # Ch. 3 Slide 27: Min-Max, Z-Score, Decimal Scaling
        mm = min_max_normalize([12000.0, 73600.0, 98000.0])
        self.assertAlmostEqual(float(mm[1]), 0.7163, places=3)

        # Synthetic array with exact mean=54000 and std=16000 -> v=73600 -> z=1.225
        z_arr = z_score_normalize([54000.0 - 16000.0, 54000.0 + 16000.0])
        self.assertAlmostEqual(float(z_arr[1]), 1.0, places=6)
        self.assertAlmostEqual((73600.0 - 54000.0) / 16000.0, 1.225, places=3)

        ds, j_exp = decimal_scaling_normalize([-986.0, 917.0])
        self.assertEqual(j_exp, 3)
        self.assertAlmostEqual(float(ds[0]), -0.986, places=4)
        self.assertAlmostEqual(float(ds[1]), 0.917, places=4)

    def test_ch04_id3_c45_cart_exact_slide_examples(self) -> None:
        # Ch. 4 Slides 19-33: Play Golf (14 tuples, 9 Yes / 5 No; Outlook: 5 Sunny, 4 Overcast, 5 Rainy)
        outlook = pd.Series(
            ["Rainy", "Rainy", "Overcast", "Sunny", "Sunny", "Sunny", "Overcast",
             "Rainy", "Rainy", "Sunny", "Rainy", "Overcast", "Overcast", "Sunny"]
        )
        play_golf = pd.Series(
            ["No", "No", "Yes", "Yes", "Yes", "No", "Yes",
             "No", "Yes", "Yes", "Yes", "Yes", "Yes", "No"]
        )
        info_d, info_a, gain = compute_information_gain(outlook, play_golf)
        self.assertAlmostEqual(info_d, 0.9403, places=3)
        self.assertAlmostEqual(info_a, 0.6935, places=3)
        self.assertAlmostEqual(gain, 0.2467, places=3)

        _, split_info, gain_ratio = compute_gain_ratio(outlook, play_golf)
        self.assertAlmostEqual(split_info, 1.5774, places=2)
        self.assertAlmostEqual(gain_ratio, 0.1564, places=2)

        # Ch. 4 Slide 35: buys_computer Gini Index on income (9 yes, 5 no; low+med: 7y/3n, high: 2y/2n)
        income = pd.Series(
            ["high", "high", "high", "medium", "low", "low", "low",
             "medium", "low", "medium", "medium", "medium", "high", "medium"]
        )
        buys = pd.Series(
            ["no", "no", "yes", "yes", "yes", "no", "yes",
             "no", "yes", "yes", "yes", "yes", "yes", "no"]
        )
        gini_d, gini_a, _, best_split = compute_best_binary_gini(income, buys)
        self.assertAlmostEqual(gini_d, 0.4592, places=3)
        self.assertAlmostEqual(gini_a, 0.4429, places=3)
        self.assertEqual(best_split, "{high}")

    def test_ch04_rule_assessment_and_generated_outputs(self) -> None:
        # Ch. 4 Slide 39: n_covers=5 out of |D|=14, n_correct=3 -> Coverage=5/14, Accuracy=3/5
        mask = np.array([True] * 5 + [False] * 9)
        y_true = np.array([1, 1, 1, 0, 0] + [0] * 9)
        assessed = assess_rule(mask, y_true, predicted_class=1)
        self.assertEqual(assessed["n_covers"], 5)
        self.assertEqual(assessed["n_correct"], 3)
        self.assertAlmostEqual(assessed["coverage"], 5 / 14, places=3)
        self.assertAlmostEqual(assessed["accuracy"], 0.6, places=4)

        expected_outputs = [
            "ch03_chi_square_nominal.csv",
            "ch03_covariance_correlation.csv",
            "ch03_normalization_binning.json",
            "ch04_attribute_selection_measures.csv",
            "ch04_decision_tree_rules.csv",
            "ch04_extended_evaluation.csv",
            "ch03_ch04_theory_summary.json",
        ]
        for fname in expected_outputs:
            fpath = METRICS_DIR / fname
            self.assertTrue(fpath.exists(), f"Missing generated metric file: {fpath}")
            self.assertGreater(fpath.stat().st_size, 10)


if __name__ == "__main__":
    unittest.main()
