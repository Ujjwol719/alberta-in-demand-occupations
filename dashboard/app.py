"""Alberta In-Demand Occupations dashboard (Streamlit).

Run: streamlit run dashboard/app.py
Data: data/processed/stef_clean.csv (built by src/clean.py)
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "stef_clean.csv"

st.set_page_config(page_title="Alberta In-Demand Occupations", layout="wide")
st.title("Alberta In-Demand Occupations")
st.caption("Source: Alberta Short-Term Employment Forecast 2024-2026 (open.alberta.ca) · Built by Youju")

df = pd.read_csv(DATA, dtype={"noc_code": str})

col1, col2, col3 = st.columns(3)
col1.metric("Occupations tracked", len(df))
col2.metric("In shortage", int((df["tightness_score"] > 0).sum()))
col3.metric("Data roles in shortage", int(((df["is_data_role"]) & (df["tightness_score"] > 0)).sum()))

st.subheader("Headline for data / ML job seekers")
data_roles = df[df["is_data_role"]].sort_values("tightness_score", ascending=False)
st.dataframe(data_roles[["noc_code", "occupation", "tightness"]], use_container_width=True)
st.info("Database analysts and data administrators: Notable Shortage. Data scientists: Mild Shortage.")

st.subheader("All occupations by tightness")
counts = df["tightness"].value_counts().reindex(
    ["Notable Shortage", "Mild Shortage", "Relatively Balanced", "Mild Surplus", "Notable Surplus"]
)
fig = px.bar(counts, labels={"index": "Category", "value": "Occupations"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("Search occupations")
query = st.text_input("Type part of an occupation name")
category = st.multiselect("Category", sorted(df["tightness"].unique()))
view = df
if query:
    view = view[view["occupation"].str.contains(query, case=False, na=False)]
if category:
    view = view[view["tightness"].isin(category)]
st.dataframe(view[["noc_code", "occupation", "tightness"]], use_container_width=True)
