from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "acr_analytics.db"

st.set_page_config(page_title="Banco ACR — Analítica de Clientes", page_icon="📊", layout="wide")
st.title("Banco ACR — Analítica de Clientes")
st.caption("Vista operativa de segmentos de clientes y cartera prioritaria · Proyecto académico INACAP")

if not DATABASE.exists():
    st.error("Ejecuta python scripts/run_pipeline.py antes de abrir el dashboard.")
    st.stop()

with sqlite3.connect(DATABASE) as connection:
    segments = pd.read_sql_query(
        "SELECT * FROM vw_segment_summary ORDER BY customers DESC",
        connection,
    )
    priority = pd.read_sql_query(
        "SELECT * FROM priority_customers ORDER BY priority_rank",
        connection,
    )

total = int(segments["customers"].sum())
average_age = float((segments["customers"] * segments["average_age"]).sum() / total)
column_1, column_2, column_3, column_4 = st.columns(4)
column_1.metric("Clientes", f"{total:,}")
column_2.metric("Segmentos", len(segments))
column_3.metric("Edad promedio", f"{average_age:.1f}")
column_4.metric("Clientes prioritarios", len(priority))

left, right = st.columns([1, 1])
with left:
    st.subheader("Clientes por segmento")
    st.bar_chart(segments.set_index("segment_name")["customers"], color="#2457D6")
with right:
    st.subheader("Saldo promedio por segmento")
    st.bar_chart(segments.set_index("segment_name")["average_balance"], color="#F28C28")

st.subheader("Perfil de segmentos")
segments_display = segments.rename(
    columns={
        "segment_name": "Segmento",
        "customers": "Clientes",
        "average_age": "Edad promedio",
        "average_balance": "Saldo promedio (CLP)",
        "arrears_rate_pct": "% mora",
        "mortgage_rate_pct": "% hipotecario",
        "consumer_loan_rate_pct": "% consumo",
        "investments_rate_pct": "% inversiones",
    }
)
st.dataframe(segments_display, use_container_width=True, hide_index=True)

st.subheader("Top 200 clientes de referencia")
segment_filter = st.multiselect(
    "Segmento",
    sorted(priority["segment_name"].unique()),
    placeholder="Selecciona segmentos",
)
filtered = priority if not segment_filter else priority[priority["segment_name"].isin(segment_filter)]
filtered_display = filtered[
    [
        "priority_rank",
        "customer_id",
        "age",
        "education",
        "employment",
        "segment_name",
        "campaign_score",
    ]
].rename(
    columns={
        "priority_rank": "Ranking",
        "customer_id": "ID Cliente",
        "age": "Edad",
        "education": "Nivel educacional",
        "employment": "Actividad laboral",
        "segment_name": "Segmento",
        "campaign_score": "Score comercial",
    }
)
st.dataframe(filtered_display, use_container_width=True, hide_index=True)
