"""Alberta In-Demand Occupations dashboard (Streamlit) — Colourful Alberta theme.

Run: streamlit run dashboard/app.py
Data: data/processed/stef_clean.csv (built by src/clean.py)
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "stef_clean.csv"

# Alberta colours: sky, wheat gold, Rockies teal, sunset orange, prairie green
COLOURS = {
    "Notable Shortage": "#E4572E",
    "Mild Shortage": "#F2A541",
    "Relatively Balanced": "#2A9D8F",
    "Mild Surplus": "#457B9D",
    "Notable Surplus": "#6D597A",
}
ORDER = list(COLOURS.keys())

st.set_page_config(page_title="Alberta In-Demand Occupations", page_icon="🍁", layout="wide")

st.markdown(
    """
    <style>
    .hero {background: linear-gradient(90deg,#0B3954,#087E8B 45%,#F2A541);
           padding: 2rem; border-radius: 18px; color: white; margin-bottom: 1.2rem;}
    .hero h1 {color: white; margin: 0; font-size: 2.4rem;}
    .hero p {color: #EAF6F6; margin: .4rem 0 0;}
    .card {background: white; border-radius: 14px; padding: 1.1rem;
           box-shadow: 0 4px 18px rgba(11,57,84,.12); text-align: center;}
    .card .num {font-size: 2rem; font-weight: 800; color: #0B3954;}
    .card .lab {color: #5A6C7D;}
    </style>
    <div class="hero">
      <h1>🍁 Alberta In-Demand Occupations</h1>
      <p>Which jobs does Alberta need most? Data: Alberta Short-Term Employment Forecast 2024–2026 (open.alberta.ca) · Built by Youju</p>
    </div>
    """,
    unsafe_allow_html=True,
)

df = pd.read_csv(DATA, dtype={"noc_code": str})

cards = [
    (len(df), "Occupations tracked"),
    (int((df["tightness_score"] > 0).sum()), "In shortage"),
    (int(((df["is_data_role"]) & (df["tightness_score"] > 0)).sum()), "Data roles in shortage"),
]
for col, (num, lab) in zip(st.columns(3), cards):
    col.markdown(f'<div class="card"><div class="num">{num}</div><div class="lab">{lab}</div></div>',
                 unsafe_allow_html=True)

st.subheader("💻 Headline for data / ML job seekers")
data_roles = df[df["is_data_role"]].sort_values("tightness_score", ascending=False)
st.dataframe(data_roles[["noc_code", "occupation", "tightness"]], use_container_width=True)
st.success("Database analysts and data administrators: **Notable Shortage** · Data scientists: **Mild Shortage**")

st.subheader("📊 All occupations by tightness")
counts = df["tightness"].value_counts().reindex(ORDER).rename_axis("Category").reset_index(name="Occupations")
fig = px.bar(counts, x="Category", y="Occupations", color="Category",
             color_discrete_map=COLOURS, text="Occupations")
fig.update_layout(showlegend=False, plot_bgcolor="white")
st.plotly_chart(fig, use_container_width=True)

st.subheader("🔎 Search occupations")
query = st.text_input("Type part of an occupation name")
category = st.multiselect("Category", ORDER)
view = df
if query:
    view = view[view["occupation"].str.contains(query, case=False, na=False)]
if category:
    view = view[view["tightness"].isin(category)]
st.dataframe(view[["noc_code", "occupation", "tightness"]], use_container_width=True)

st.subheader("📍 Edmonton region (2023–2033 outlook)")
try:
    edm = pd.read_csv(ROOT / "data" / "processed" / "edmonton_outlook_clean.csv")
    focus = edm[edm["occupation"].str.startswith("212", na=False)]
    if not focus.empty:
        r = focus.iloc[0]
        st.success(f"Edmonton applied-science professionals (NOC 212, includes data scientists & database analysts): "
                   f"{int(r['emp_2023']):,} jobs in 2023 → {int(r['emp_2033']):,} forecast in 2033 "
                   f"({r['avg_growth']*100:.1f}% average annual growth).")
    st.dataframe(edm.sort_values("avg_growth", ascending=False).head(15), use_container_width=True)
except FileNotFoundError:
    st.info("Edmonton regional data file not found yet.")

st.caption("Pipeline: Alberta open data → Python cleaning → SQL → this dashboard. "
           "GitHub: Ujjwol719/alberta-in-demand-occupations")
