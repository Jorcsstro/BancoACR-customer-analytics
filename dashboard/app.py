from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "acr_analytics.db"

st.set_page_config(page_title="ACR Customer Analytics", page_icon="📊", layout="wide")
st.title("ACR Customer Analytics")
st.caption("Operational view of customer segments and priority customers")

if not DATABASE.exists():
    st.error("Run python scripts/run_pipeline.py before opening the dashboard.")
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
column_1.metric("Customers", f"{total:,}")
column_2.metric("Segments", len(segments))
column_3.metric("Average age", f"{average_age:.1f}")
column_4.metric("Priority customers", len(priority))

left, right = st.columns([1, 1])
with left:
    st.subheader("Customers by segment")
    st.bar_chart(segments.set_index("segment_name")["customers"], color="#2457D6")
with right:
    st.subheader("Average balance by segment")
    st.bar_chart(segments.set_index("segment_name")["average_balance"], color="#F28C28")

st.subheader("Segment profile")
st.dataframe(segments, use_container_width=True, hide_index=True)

st.subheader("Top 200 reference customers")
segment_filter = st.multiselect("Segment", sorted(priority["segment_name"].unique()))
filtered = priority if not segment_filter else priority[priority["segment_name"].isin(segment_filter)]
st.dataframe(
    filtered[
        [
            "priority_rank",
            "customer_id",
            "age",
            "education",
            "employment",
            "segment_name",
            "campaign_score",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)
