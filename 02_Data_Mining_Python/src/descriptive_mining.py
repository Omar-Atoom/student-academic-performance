"""Descriptive Data Mining: K-Means Student Personas & Apriori Association Rules."""

from __future__ import annotations

# * ============================================================
# * Descriptive Mining: تجميع الطلبة وقواعد الخطر
# * Runs K-Means (k=4 student groups) + PCA projection +
# * Apriori association rules (Support, Confidence, Lift).
# * ============================================================

import json
from itertools import combinations
from typing import Any, Dict, List, Set

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from config import METRICS_DIR, MODELS_DIR, PASS_THRESHOLD, RANDOM_STATE

CLUSTER_FEATURES = [
    "studytime",
    "failures",
    "absences",
    "goout",
    "Dalc",
    "Walc",
    "Medu",
    "Fedu",
    "G3",
]


def run_kmeans_personas(df: pd.DataFrame, save_outputs: bool = True) -> Dict[str, Any]:
    """Sweep k=2..8, select interpretable k=4 personas, and compute PCA projection."""
    X = df[CLUSTER_FEATURES].to_numpy(dtype=float)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    sweep = []
    for k in range(2, 9):
        km = KMeans(n_clusters=k, n_init=20, random_state=RANDOM_STATE)
        labels = km.fit_predict(X_scaled)
        sweep.append(
            {
                "k": int(k),
                "inertia": round(float(km.inertia_), 2),
                "silhouette": round(float(silhouette_score(X_scaled, labels)), 4),
            }
        )

    # k=4 provides actionable academic persona separation (High Achievers, Steady Performers,
    # Socially Distracted / Alcohol-Risk, Chronic Failure / Absenteeism Risk)
    chosen_k = 4
    final_km = KMeans(n_clusters=chosen_k, n_init=25, random_state=RANDOM_STATE)
    cluster_ids = final_km.fit_predict(X_scaled)
    chosen_sil = float(silhouette_score(X_scaled, cluster_ids))

    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    coords = pca.fit_transform(X_scaled)

    work = df.copy()
    work["cluster_id"] = cluster_ids
    work["pca_x"] = coords[:, 0]
    work["pca_y"] = coords[:, 1]

    # Build deterministic persona names sorted by average G3 descending
    cluster_stats_raw = []
    for cid in range(chosen_k):
        sub = work[work["cluster_id"] == cid]
        cluster_stats_raw.append(
            {
                "cluster_id": int(cid),
                "count": int(len(sub)),
                "pct_of_total": round(float(len(sub) / len(work) * 100.0), 2),
                "mean_G3": round(float(sub["G3"].mean()), 2),
                "fail_rate_pct": round(float((sub["G3"] < PASS_THRESHOLD).mean() * 100.0), 2),
                "mean_studytime": round(float(sub["studytime"].mean()), 2),
                "mean_failures": round(float(sub["failures"].mean()), 2),
                "mean_absences": round(float(sub["absences"].mean()), 2),
                "mean_alcohol": round(float(((sub["Dalc"] + sub["Walc"]) / 2.0).mean()), 2),
                "mean_parent_edu": round(float(((sub["Medu"] + sub["Fedu"]) / 2.0).mean()), 2),
            }
        )

    ordered = sorted(cluster_stats_raw, key=lambda c: c["mean_G3"], reverse=True)
    persona_names = {}
    for rank, item in enumerate(ordered):
        cid = item["cluster_id"]
        if rank == 0:
            label = "Persona 1: High-Achieving Supported Scholars"
        elif rank == 1:
            label = "Persona 2: Steady Moderate Performers"
        elif rank == 2:
            if item["mean_alcohol"] >= 2.2:
                label = "Persona 3: Social & Lifestyle-Distracted Learners"
            else:
                label = "Persona 3: Borderline Effort-Sensitive Learners"
        else:
            label = "Persona 4: High-Risk Chronic Failure & Absence Cohort"
        item["persona_label"] = label
        persona_names[cid] = label

    work["persona_label"] = work["cluster_id"].map(persona_names)

    summary = {
        "features_used": CLUSTER_FEATURES,
        "k_sweep": sweep,
        "chosen_k": chosen_k,
        "chosen_silhouette": round(chosen_sil, 4),
        "pca_explained_variance_ratio": [round(float(x), 4) for x in pca.explained_variance_ratio_],
        "personas": ordered,
    }

    if save_outputs:
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {"scaler": scaler, "kmeans": final_km, "pca": pca, "persona_names": persona_names},
            MODELS_DIR / "kmeans_personas.joblib",
        )
        pd.DataFrame(ordered).to_csv(METRICS_DIR / "kmeans_personas.csv", index=False)
        work[["student_group_id", "subject", "G3", "cluster_id", "persona_label", "pca_x", "pca_y"]].to_csv(
            METRICS_DIR / "kmeans_student_assignments.csv", index=False
        )
        with open(METRICS_DIR / "kmeans_personas.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)

    return summary


def _encode_transactions(df: pd.DataFrame) -> List[Set[str]]:
    """Convert student records into discrete binary items for Apriori rule mining."""
    txns: List[Set[str]] = []
    for _, r in df.iterrows():
        items: Set[str] = set()
        items.add(f"subject={r['subject']}")
        items.add("failures>=1" if r["failures"] >= 1 else "failures=0")
        items.add("absences>=10" if r["absences"] >= 10 else "absences<10")
        items.add("studytime<=1" if r["studytime"] <= 1 else ("studytime>=3" if r["studytime"] >= 3 else "studytime=2"))
        if (r["Dalc"] + r["Walc"]) / 2.0 >= 2.5:
            items.add("alcohol_high")
        if r["goout"] >= 4:
            items.add("goout_high")
        if (r["Medu"] + r["Fedu"]) / 2.0 <= 1.5:
            items.add("parent_edu_low")
        elif (r["Medu"] + r["Fedu"]) / 2.0 >= 3.0:
            items.add("parent_edu_high")
        if str(r["higher"]).lower() == "no":
            items.add("higher_ed=no")
        if str(r["internet"]).lower() == "no":
            items.add("internet=no")
        if str(r["schoolsup"]).lower() == "yes":
            items.add("schoolsup=yes")
        if str(r["romantic"]).lower() == "yes":
            items.add("romantic=yes")

        if r["G3"] < PASS_THRESHOLD:
            items.add("Outcome=Fail")
        elif r["G3"] >= 14:
            items.add("Outcome=HighPerformer")
        else:
            items.add("Outcome=PassMid")

        txns.append(items)
    return txns


def run_association_rules(
    df: pd.DataFrame,
    min_support: float = 0.04,
    min_confidence: float = 0.45,
    min_lift: float = 1.20,
    max_len: int = 3,
    save_outputs: bool = True,
) -> pd.DataFrame:
    """Mine Apriori frequent itemsets and outcome-focused association rules (Han et al. Ch06)."""
    txns = _encode_transactions(df)
    n_txns = float(len(txns))
    all_items = sorted({it for t in txns for it in t})

    # Level-wise Apriori frequent itemset discovery
    freq_itemsets: Dict[frozenset, float] = {}
    current_candidates = [frozenset([it]) for it in all_items]

    for k in range(1, max_len + 1):
        next_freq: Dict[frozenset, float] = {}
        for cand in current_candidates:
            sup = sum(1 for t in txns if cand.issubset(t)) / n_txns
            if sup >= min_support:
                next_freq[cand] = sup
        if not next_freq:
            break
        freq_itemsets.update(next_freq)

        # Generate (k+1)-candidates with Apriori downward-closure pruning
        prev_list = list(next_freq.keys())
        raw_cands = set()
        for i in range(len(prev_list)):
            for j in range(i + 1, len(prev_list)):
                union = prev_list[i] | prev_list[j]
                if len(union) == k + 1:
                    # Check all k-subsets are frequent
                    if all(frozenset(sub) in next_freq for sub in combinations(union, k)):
                        raw_cands.add(union)
        current_candidates = sorted(raw_cands, key=lambda x: tuple(sorted(x)))

    target_outcomes = {"Outcome=Fail", "Outcome=HighPerformer"}
    rules = []
    for itemset, sup_ab in freq_itemsets.items():
        if len(itemset) < 2:
            continue
        for outcome in target_outcomes:
            if outcome not in itemset:
                continue
            antecedent = itemset - frozenset([outcome])
            if not antecedent or antecedent not in freq_itemsets:
                continue
            # Exclude other outcomes from antecedent
            if any(it.startswith("Outcome=") for it in antecedent):
                continue
            sup_a = freq_itemsets[antecedent]
            sup_b = freq_itemsets[frozenset([outcome])]
            conf = sup_ab / sup_a
            lift = conf / sup_b
            if conf >= min_confidence and lift >= min_lift:
                rules.append(
                    {
                        "antecedent": " AND ".join(sorted(antecedent)),
                        "consequent": outcome,
                        "support": round(float(sup_ab), 4),
                        "confidence": round(float(conf), 4),
                        "lift": round(float(lift), 4),
                        "conviction": round(float((1.0 - sup_b) / max(1.0 - conf, 1e-6)), 3),
                        "rule_count": int(round(sup_ab * n_txns)),
                    }
                )

    rules_df = pd.DataFrame(rules)
    if not rules_df.empty:
        rules_df = rules_df.sort_values(by=["lift", "confidence", "support"], ascending=False).reset_index(drop=True)

    if save_outputs:
        METRICS_DIR.mkdir(parents=True, exist_ok=True)
        rules_df.to_csv(METRICS_DIR / "association_rules.csv", index=False)
        with open(METRICS_DIR / "association_rules.json", "w", encoding="utf-8") as f:
            json.dump(rules_df.to_dict(orient="records"), f, indent=2)

    return rules_df
