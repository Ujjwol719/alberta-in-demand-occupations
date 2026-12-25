"""Alberta In-Demand Occupations — custom-designed Streamlit app.

Run: streamlit run dashboard/app.py
Data: data/processed/stef_clean.csv (Alberta STEF 2024-2026, open.alberta.ca)
"""
import html
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "stef_clean.csv"
EDMONTON = ROOT / "data" / "processed" / "edmonton_outlook_clean.csv"
CALGARY = ROOT / "data" / "processed" / "calgary_outlook_clean.csv"

SECTORS = {
    "0": "Senior management",
    "1": "Business, finance and administration",
    "2": "Natural and applied sciences",
    "3": "Health",
    "4": "Education, law, social, community and government",
    "5": "Art, culture, recreation and sport",
    "6": "Sales and service",
    "7": "Trades, transport and equipment operators",
    "8": "Natural resources and agriculture",
    "9": "Manufacturing and utilities",
}
TEER = {
    "0": "Management",
    "1": "University degree",
    "2": "College diploma, or apprenticeship of 2+ years",
    "3": "College diploma, or apprenticeship under 2 years",
    "4": "High school or several weeks of training",
    "5": "Short demonstration, no formal education",
}
# Forecast colours: blue (shortage) -> grey (balanced) -> ochre (surplus).
# Dark enough for white text where text sits on them.
FORECAST = [
    ("Notable Shortage", "#0B4F8A", "Many more openings than workers are expected."),
    ("Mild Shortage", "#3E7CB1", "More openings than workers are expected."),
    ("Relatively Balanced", "#8A939B", "Openings and workers are expected to be about even."),
    ("Mild Surplus", "#C98A1B", "More workers than openings are expected."),
    ("Notable Surplus", "#8A5A00", "Many more workers than openings are expected."),
]
COLOUR = {name: c for name, c, _ in FORECAST}
EXPLAIN = {name: e for name, _, e in FORECAST}

st.set_page_config(page_title="Alberta In-Demand Occupations", layout="wide")

st.markdown(
    """
    <link href="https://fonts.googleapis.com/css2?family=Overpass:wght@400;600;800&display=swap" rel="stylesheet">
    <style>
    html, body, [class*="css"] { font-family: 'Overpass', sans-serif; }
    .block-container { max-width: 1080px; padding-top: 2rem; }
    h1.ab { font-size: 2.6rem; line-height: 1.12; color: #12302B; font-weight: 800; margin: 0 0 .4rem; }
    .ab-sub { color: #3D4A44; font-size: 1.05rem; max-width: 44rem; }
    .ab-rule { height: 6px; background: #F2C230; width: 72px; margin: 1rem 0 1.4rem; }
    .ab-detail { border-left: 6px solid #0B4F8A; padding: .2rem 0 .2rem 1rem; margin: 1rem 0; }
    .ab-detail h2 { margin: 0 0 .2rem; color: #12302B; }
    .ab-meta { color: #3D4A44; }
    .scale { display: flex; gap: 4px; margin: .8rem 0 .3rem; flex-wrap: wrap; }
    .scale div { flex: 1 1 90px; padding: .45rem .4rem; color: #fff; font-size: .8rem;
                 text-align: center; border-radius: 4px; opacity: .45; }
    .scale div.on { opacity: 1; outline: 3px solid #12302B; font-weight: 700; }
    .legend { display: flex; gap: 1rem; flex-wrap: wrap; margin: .5rem 0; font-size: .9rem; }
    .legend span i { display: inline-block; width: 14px; height: 14px; margin-right: .35rem;
                     vertical-align: -2px; border-radius: 2px; }
    .sector-row { margin: .55rem 0; }
    .sector-name { font-weight: 600; color: #12302B; font-size: .92rem; margin-bottom: .2rem; }
    .squares { display: flex; flex-wrap: wrap; gap: 3px; }
    .sq { width: 16px; height: 16px; border-radius: 2px; display: inline-block; }
    .sq.sel { outline: 3px solid #12302B; outline-offset: 1px; }
    button:focus-visible, a:focus-visible, input:focus-visible { outline: 3px solid #0B4F8A !important; }
    @media (max-width: 480px) { h1.ab { font-size: 1.9rem; } .sq { width: 13px; height: 13px; } }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load():
    df = pd.read_csv(DATA, dtype={"noc_code": str})
    df["noc_code"] = df["noc_code"].str.zfill(5)
    df["sector"] = df["noc_code"].str[0].map(SECTORS)
    df["education"] = df["noc_code"].str[1].map(TEER)
    return df


df = load()

# Left-side options: click one and the page changes.
with st.sidebar:
    st.header("Options")
    view = st.radio(
        "What do you want to see?",
        ["Find my job", "All jobs map", "Top shortage jobs", "Data and tech roles", "Edmonton region", "Calgary region", "Best for newcomers", "Wage / salary"],
    )
    st.divider()
    sector_pick = st.multiselect("Sector", list(SECTORS.values()))
    forecast_pick = st.multiselect("Forecast", [name for name, _, _ in FORECAST])
    education_pick = st.multiselect("Usual education", list(dict.fromkeys(TEER.values())))
    st.caption("Filters change the map and table below.")

total = len(df)
shortage = int((df["tightness_score"] > 0).sum())
counts = df["tightness"].value_counts()

# --- 1. Opening -------------------------------------------------------------
st.markdown(
    f'<h1 class="ab">{shortage} of {total} occupations in Alberta are forecast '
    f'to be short of workers.</h1>'
    f'<p class="ab-sub">Shortage means more openings are expected than available workers. '
    f'This covers 2024–2026. It is a forecast, not a guarantee of a job.</p>'
    f'<div class="ab-rule"></div>',
    unsafe_allow_html=True,
)

names = df.sort_values("occupation")["occupation"].tolist()
by_name = df.set_index("occupation")
by_code = df.set_index("noc_code")

# Selected job lives in the URL (?noc=21211) so links can be shared.
url_noc = st.query_params.get("noc")
default_name = None
if url_noc and url_noc in by_code.index:
    default_name = by_code.loc[url_noc, "occupation"]

st.markdown(
    '<p class="ab-meta"><strong>Location:</strong> Alberta (all regions) for the shortage forecast below. '
    'Edmonton region outlook is shown further down this page.</p>',
    unsafe_allow_html=True,
)

query = st.text_input("Search your occupation", placeholder="Start typing, for example: data, nurse, welder")
if query:
    hits = [n for n in names if query.lower() in n.lower()]
    if not hits:
        st.warning(f'No occupation matches “{query}”. Try a shorter word, or browse the map below.')
        chosen = None
    else:
        chosen = st.selectbox("Choose your occupation", hits)
else:
    chosen = st.selectbox(
        "Or choose from the list",
        names,
        index=names.index(default_name) if default_name in names else None,
        placeholder="Choose an occupation",
    )

selected = None
if chosen:
    selected = by_name.loc[chosen]
    if st.query_params.get("noc") != selected["noc_code"]:
        st.query_params["noc"] = selected["noc_code"]

# --- 2. Occupation detail ----------------------------------------------------
if selected is not None:
    scale = "".join(
        f'<div class="{"on" if name == selected["tightness"] else ""}" '
        f'style="background:{colour}">{html.escape(name)}</div>'
        for name, colour, _ in FORECAST
    )
    st.markdown(
        f'<div class="ab-detail"><h2>{html.escape(str(selected.name))}</h2>'
        f'<p class="ab-meta">NOC {html.escape(selected["noc_code"])} · '
        f'{html.escape(selected["sector"])} · Usual education: {html.escape(selected["education"])}</p>'
        f'<p><strong>{html.escape(selected["tightness"])}.</strong> '
        f'{html.escape(EXPLAIN[selected["tightness"]])}</p>'
        f'<div class="scale">{scale}</div></div>',
        unsafe_allow_html=True,
    )

    wage_path = ROOT / "data" / "processed" / "alberta_wages_clean.csv"
    if wage_path.exists():
        wages = pd.read_csv(wage_path, dtype={"noc_code": str})
        w = wages[(wages["noc_code"] == selected["noc_code"]) &
                  (wages["region"].isin(["Alberta", "Edmonton", "Calgary"]))]
        if not w.empty:
            st.write("**Wage (Job Bank 2026, hourly unless marked annual):**")
            st.dataframe(w[["region", "low", "median", "high"]].rename(
                columns={"region": "Region", "low": "Low $", "median": "Median $", "high": "High $"}),
                width="stretch", hide_index=True)

    # Similar occupations in shortage: longest shared NOC prefix, then sector.
    code = selected["noc_code"]
    pool = df[(df["tightness_score"] > 0) & (df["noc_code"] != code)].copy()

    def rank(row):
        shared = 0
        for a, b in zip(code, row["noc_code"]):
            if a != b:
                break
            shared += 1
        return (-shared, -row["tightness_score"], row["occupation"])

    pool["rank"] = pool.apply(rank, axis=1)
    similar = pool.sort_values("rank").head(6)
    # Keep only genuinely related: shared prefix of 3+ digits, or same sector.
    similar = similar[
        similar.apply(lambda r: r["rank"][0] <= -3 or r["sector"] == selected["sector"], axis=1)
    ]
    st.subheader("Similar work forecast to be short of workers")
    if similar.empty:
        st.write("No similar occupations are forecast to be short of workers. Browse the map below instead.")
    else:
        for _, row in similar.iterrows():
            if st.button(f'{row["occupation"]} — {row["tightness"]}', key=f'sim-{row["noc_code"]}'):
                st.query_params["noc"] = row["noc_code"]
                st.rerun()

# --- 3. Map of all jobs -------------------------------------------------------
st.subheader(f"Every occupation ({total})")
st.write("One square per occupation, grouped by sector. Blue means shortage. Ochre means surplus. "
         "Hover or tap a square to see its name and forecast.")
legend = "".join(
    f'<span><i style="background:{colour}"></i>{html.escape(name)} ({int(counts.get(name, 0))})</span>'
    for name, colour, _ in FORECAST
)
st.markdown(f'<div class="legend">{legend}</div>', unsafe_allow_html=True)

filtered = df
if sector_pick:
    filtered = filtered[filtered["sector"].isin(sector_pick)]
if forecast_pick:
    filtered = filtered[filtered["tightness"].isin(forecast_pick)]
if education_pick:
    filtered = filtered[filtered["education"].isin(education_pick)]
st.write(f"Showing {len(filtered)} of {total} occupations with your options.")

# Bars: occupations per forecast category
bar_counts = filtered["tightness"].value_counts()
bars = "".join(
    f'<div style="display:flex;align-items:center;gap:.6rem;margin:.25rem 0">'
    f'<span style="width:150px">{html.escape(name)}</span>'
    f'<span style="height:18px;background:{colour};width:{int(bar_counts.get(name,0))}px;max-width:55%"></span>'
    f'<strong>{int(bar_counts.get(name,0))}</strong></div>'
    for name, colour, _ in FORECAST
)
st.markdown(bars, unsafe_allow_html=True)

if view == "Top shortage jobs":
    st.subheader("Top shortage jobs")
    top = filtered[filtered["tightness_score"] > 0].sort_values(
        ["tightness_score", "occupation"], ascending=[False, True]
    ).head(20)
    for _, row in top.iterrows():
        if st.button(f'{row["occupation"]} — {row["tightness"]}', key=f'top-{row["noc_code"]}'):
            st.query_params["noc"] = row["noc_code"]
            st.rerun()

sel_code = selected["noc_code"] if selected is not None else None
rows_html = []
for digit, sector_name in SECTORS.items():
    part = filtered[filtered["noc_code"].str[0] == digit].sort_values(
        ["tightness_score", "occupation"], ascending=[False, True]
    )
    if part.empty:
        continue
    squares = "".join(
        f'<span class="sq{" sel" if r.noc_code == sel_code else ""}" '
        f'style="background:{COLOUR[r.tightness]}" '
        f'title="{html.escape(r.occupation)} ({r.noc_code}) — {html.escape(r.tightness)}"></span>'
        for r in part.itertuples()
    )
    rows_html.append(
        f'<div class="sector-row"><div class="sector-name">{html.escape(sector_name)} '
        f'({len(part)})</div><div class="squares">{squares}</div></div>'
    )
st.markdown("".join(rows_html), unsafe_allow_html=True)

with st.expander("Searchable table (same data as the map)"):
    table_query = st.text_input("Filter the table", key="table-filter")
    table = df[["noc_code", "occupation", "sector", "education", "tightness"]].rename(
        columns={"noc_code": "NOC", "occupation": "Occupation", "sector": "Sector",
                 "education": "Usual education", "tightness": "Forecast"}
    )
    if table_query:
        table = table[table["Occupation"].str.contains(table_query, case=False, na=False)]
    st.dataframe(table, width="stretch", hide_index=True)

# --- 4. Data and tech roles ----------------------------------------------------
st.subheader("Data and tech roles")
tech = df[df["is_data_role"] == True].sort_values(  # noqa: E712
    ["tightness_score", "occupation"], ascending=[False, True]
)
st.dataframe(
    tech[["noc_code", "occupation", "tightness"]].rename(
        columns={"noc_code": "NOC", "occupation": "Occupation", "tightness": "Forecast"}
    ),
    width="stretch",
    hide_index=True,
)

# Edmonton region outlook, if present (kept from the earlier version).
st.subheader("Location: Edmonton region")
if EDMONTON.exists():
    edm = pd.read_csv(EDMONTON)
    focus = edm[edm["occupation"].str.startswith("212", na=False)]
    if not focus.empty:
        r = focus.iloc[0]
        st.write(
            f"Edmonton region: applied-science professionals (NOC 212, which includes data "
            f"scientists and database analysts) are forecast to grow from "
            f"{int(r['emp_2023']):,} jobs in 2023 to {int(r['emp_2033']):,} in 2033."
        )

st.subheader("Best for newcomers")
st.write("Shortage jobs with a lower training barrier (TEER 3, 4 or 5). "
         "These usually need a college diploma under 2 years, high school, or short training.")
newcomer = df[(df["tightness_score"] > 0) & (df["noc_code"].str[1].isin(["3", "4", "5"]))].sort_values(
    ["tightness_score", "occupation"], ascending=[False, True]
).head(20)
for _, row in newcomer.iterrows():
    if st.button(f'{row["occupation"]} — {row["tightness"]} · {row["education"]}', key=f'new-{row["noc_code"]}'):
        st.query_params["noc"] = row["noc_code"]
        st.rerun()

st.subheader("Location: Calgary region")
if CALGARY.exists():
    cal = pd.read_csv(CALGARY)
    focus = cal[cal["occupation"].str.startswith("212", na=False)]
    if not focus.empty:
        r = focus.iloc[0]
        st.write(
            f"Calgary region: applied-science professionals (NOC 212, which includes data "
            f"scientists and database analysts) are forecast to grow from "
            f"{int(r['emp_2023']):,} jobs in 2023 to {int(r['emp_2033']):,} in 2033."
        )

# --- 5. Footer ------------------------------------------------------------------
st.divider()
st.markdown(
    "**How to read this:** Notable Shortage and Mild Shortage mean more openings than workers "
    "are expected. Relatively Balanced means about even. Mild Surplus and Notable Surplus mean "
    "more workers than openings are expected.\n\n"
    "Source: Alberta Short-Term Employment Forecast 2024–2026, open.alberta.ca. "
    "Forecast period: 2024–2026. This is a forecast, not a guarantee of a job.\n\n"
    "Built by Youju"
)
