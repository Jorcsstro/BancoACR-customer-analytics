from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def build_cluster_summary(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby(["cluster", "segment_name"], as_index=False)
        .agg(
            customers=("customer_id", "count"),
            average_age=("age", "mean"),
            under_45_pct=("age", lambda values: 100 * (values < 45).mean()),
            average_balance=("annual_average_balance", "mean"),
            arrears_rate_pct=("in_arrears", lambda values: 100 * values.mean()),
            mortgage_rate_pct=("has_mortgage", lambda values: 100 * values.mean()),
            consumer_loan_rate_pct=("has_consumer_loan", lambda values: 100 * values.mean()),
            investments_rate_pct=("has_investments", lambda values: 100 * values.mean()),
        )
        .sort_values("customers", ascending=False)
    )


def save_charts(cluster_summary: pd.DataFrame, k_validation: pd.DataFrame, output_dir: Path) -> None:
    sns.set_theme(style="whitegrid", context="talk")
    palette = ["#2457D6", "#4F7BE8", "#F28C28", "#6B7280"]

    figure, axis = plt.subplots(figsize=(10, 5.8))
    sns.barplot(
        data=cluster_summary,
        y="segment_name",
        x="customers",
        hue="segment_name",
        palette=palette,
        legend=False,
        ax=axis,
    )
    axis.set(title="Distribución de clientes por segmento", xlabel="Clientes", ylabel="")
    for container in axis.containers:
        axis.bar_label(container, fmt="{:,.0f}", padding=5, fontsize=10)
    figure.tight_layout()
    figure.savefig(output_dir / "cluster_distribution.png", dpi=180, bbox_inches="tight")
    plt.close(figure)

    figure, left_axis = plt.subplots(figsize=(10, 5.8))
    right_axis = left_axis.twinx()
    left_axis.plot(
        k_validation["k"],
        k_validation["inertia"],
        marker="o",
        linewidth=2.5,
        color="#2457D6",
        label="Inercia",
    )
    right_axis.plot(
        k_validation["k"],
        k_validation["silhouette"],
        marker="s",
        linewidth=2.5,
        color="#F28C28",
        label="Silhouette",
    )
    left_axis.axvline(4, color="#6B7280", linestyle="--", linewidth=1.5, alpha=0.8)
    left_axis.text(4.05, left_axis.get_ylim()[0], "k seleccionado", color="#4B5563", fontsize=10, va="bottom")
    left_axis.set(title="Validación de K-Means", xlabel="Número de clusters (k)", ylabel="Inercia")
    right_axis.set_ylabel("Silhouette")
    left_axis.grid(alpha=0.25)
    handles_left, labels_left = left_axis.get_legend_handles_labels()
    handles_right, labels_right = right_axis.get_legend_handles_labels()
    left_axis.legend(handles_left + handles_right, labels_left + labels_right, loc="upper center", frameon=False)
    figure.tight_layout()
    figure.savefig(output_dir / "k_validation.png", dpi=180, bbox_inches="tight")
    plt.close(figure)


def write_run_outputs(
    data: pd.DataFrame,
    priority: pd.DataFrame,
    cluster_summary: pd.DataFrame,
    k_validation: pd.DataFrame,
    quality: dict,
    selected_k: int,
    output_dir: Path,
) -> dict:
    selected_row = k_validation.loc[k_validation["k"].eq(selected_k)].iloc[0]
    summary = {
        "rows_processed": int(len(data)),
        "selected_k": int(selected_k),
        "silhouette": round(float(selected_row["silhouette"]), 4),
        "priority_customers": int(len(priority)),
        "quality": quality,
        "under_45_portfolio_pct": round(100 * float((data["age"] < 45).mean()), 2),
        "priority_under_45_pct": round(100 * float((priority["age"] < 45).mean()), 2),
        "priority_no_arrears_pct": round(100 * float((priority["in_arrears"] == 0).mean()), 2),
        "priority_average_balance": round(float(priority["annual_average_balance"].mean()), 2),
    }
    (output_dir / "run_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    cluster_summary.to_csv(output_dir / "cluster_summary.csv", index=False)
    k_validation.to_csv(output_dir / "k_validation.csv", index=False)
    executive = f"""# Resumen ejecutivo

El pipeline procesó {summary['rows_processed']:,} registros de clientes y superó todos los controles de calidad de datos configurados.

El algoritmo K-Means fue evaluado entre k={int(k_validation['k'].min())} y k={int(k_validation['k'].max())}. El modelo seleccionado de cuatro clusters obtuvo un índice Silhouette muestral de {summary['silhouette']:.3f}. Este resultado se utiliza para segmentación comercial y no para decisiones de riesgo crediticio.

La etapa de scoring seleccionó {summary['priority_customers']} clientes de referencia. El {summary['priority_under_45_pct']:.1f}% tiene menos de 45 años y el {summary['priority_no_arrears_pct']:.1f}% no registra mora en el dataset sintético. Su saldo medio anual es de CLP {summary['priority_average_balance']:,.0f}.
"""
    (output_dir / "executive_summary.md").write_text(executive, encoding="utf-8")
    save_charts(cluster_summary, k_validation, output_dir)
    return summary
