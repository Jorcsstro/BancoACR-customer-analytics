from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


def evaluate_cluster_counts(matrix: np.ndarray, k_values: range, sample_size: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    if len(matrix) > sample_size:
        sample_indices = rng.choice(len(matrix), size=sample_size, replace=False)
        sample = matrix[sample_indices]
    else:
        sample = matrix

    results: list[dict[str, float | int]] = []
    previous_inertia: float | None = None
    for k in k_values:
        model = KMeans(n_clusters=k, init="k-means++", n_init=10, max_iter=300, random_state=seed)
        model.fit(matrix)
        sample_model = KMeans(n_clusters=k, init="k-means++", n_init=10, max_iter=300, random_state=seed)
        sample_labels = sample_model.fit_predict(sample)
        reduction = 0.0 if previous_inertia is None else 100 * (previous_inertia - model.inertia_) / previous_inertia
        results.append(
            {
                "k": k,
                "inertia": float(model.inertia_),
                "silhouette": float(silhouette_score(sample, sample_labels)),
                "inertia_reduction_pct": float(reduction),
            }
        )
        previous_inertia = float(model.inertia_)
    return pd.DataFrame(results)


def fit_segmentation(matrix: np.ndarray, selected_k: int, seed: int) -> tuple[np.ndarray, KMeans]:
    model = KMeans(n_clusters=selected_k, init="k-means++", n_init=20, max_iter=500, random_state=seed)
    return model.fit_predict(matrix), model


def assign_segment_names(data: pd.DataFrame) -> dict[int, str]:
    summary = data.groupby("cluster").agg(
        average_age=("age", "mean"),
        single_rate=("marital_status", lambda values: (values == "Soltero").mean()),
        divorced_rate=("marital_status", lambda values: (values == "Divorciado").mean()),
        mobile_rate=("preferred_contact", lambda values: (values == "Celular").mean()),
        mortgage_rate=("has_mortgage", "mean"),
        arrears_rate=("in_arrears", "mean"),
        negative_balance_rate=("annual_average_balance", lambda values: (values < 0).mean()),
    )
    remaining = set(int(value) for value in summary.index)
    mapping: dict[int, str] = {}

    professional_singles = int(summary["single_rate"].idxmax())
    mapping[professional_singles] = "Profesionales Solteros"
    remaining.remove(professional_singles)

    independent = int(summary.loc[list(remaining), "divorced_rate"].idxmax())
    mapping[independent] = "Clientes Independientes"
    remaining.remove(independent)

    digital_family = int(summary.loc[list(remaining), "mobile_rate"].idxmax())
    mapping[digital_family] = "Familias Hipotecarias Digitales"
    remaining.remove(digital_family)

    for cluster in remaining:
        mapping[int(cluster)] = "Familias Hipotecarias Tradicionales"
    return mapping
