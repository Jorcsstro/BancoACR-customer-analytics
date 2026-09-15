from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd

from .config import load_config
from .generate_data import generate_synthetic_customers
from .model import assign_segment_names, evaluate_cluster_counts, fit_segmentation
from .quality import validate_customers
from .reporting import build_cluster_summary, write_run_outputs
from .scoring import calculate_campaign_score, select_priority_customers
from .transform import add_business_features, build_feature_matrix, standardize_columns


def _read_sql(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def run_pipeline(config_path: str | Path, input_path: str | Path | None = None) -> dict:
    root = Path(config_path).resolve().parents[1]
    config = load_config(config_path)
    project = config["project"]
    paths = {key: root / value for key, value in config["paths"].items()}
    for key in ["raw_csv", "database", "processed_csv", "top_customers_csv"]:
        paths[key].parent.mkdir(parents=True, exist_ok=True)
    paths["output_dir"].mkdir(parents=True, exist_ok=True)

    run_id = str(uuid4())
    started_at = datetime.now(timezone.utc).isoformat()
    source = str(input_path) if input_path else "synthetic_generator"

    if input_path:
        raw = standardize_columns(pd.read_csv(input_path))
    else:
        raw = generate_synthetic_customers(project["records"], project["random_seed"])
        raw.to_csv(paths["raw_csv"], index=False)

    quality = validate_customers(raw)
    enriched = add_business_features(raw)
    matrix, _ = build_feature_matrix(enriched)
    k_validation = evaluate_cluster_counts(
        matrix,
        range(project["k_min"], project["k_max"] + 1),
        project["silhouette_sample"],
        project["random_seed"],
    )
    labels, _ = fit_segmentation(matrix, project["selected_k"], project["random_seed"])
    enriched["cluster"] = labels
    segment_names = assign_segment_names(enriched)
    enriched["segment_name"] = enriched["cluster"].map(segment_names)
    enriched["campaign_score"] = calculate_campaign_score(enriched)
    priority = select_priority_customers(enriched, project["top_n"])
    cluster_summary = build_cluster_summary(enriched)

    export_columns = [column for column in enriched.columns if not column.endswith("_model")]
    enriched[export_columns].to_csv(paths["processed_csv"], index=False)
    priority[export_columns + ["priority_rank"]].to_csv(paths["top_customers_csv"], index=False)

    database = sqlite3.connect(paths["database"])
    try:
        database.executescript(_read_sql(root / "sql" / "01_schema.sql"))
        raw.to_sql("raw_customers", database, if_exists="replace", index=False)
        enriched[export_columns].to_sql("customer_segments", database, if_exists="replace", index=False)
        priority[export_columns + ["priority_rank"]].to_sql(
            "priority_customers",
            database,
            if_exists="replace",
            index=False,
        )
        database.executescript(_read_sql(root / "sql" / "02_analytics_views.sql"))
        database.execute(
            "INSERT INTO pipeline_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                run_id,
                started_at,
                datetime.now(timezone.utc).isoformat(),
                source,
                len(enriched),
                project["selected_k"],
                float(k_validation.loc[k_validation["k"].eq(project["selected_k"]), "silhouette"].iloc[0]),
                "completed",
            ),
        )
        database.commit()
    finally:
        database.close()

    return write_run_outputs(
        enriched,
        priority,
        cluster_summary,
        k_validation,
        quality.as_dict(),
        project["selected_k"],
        paths["output_dir"],
    )
