"""
Charlotte Development Explorer — an interactive dashboard over Mecklenburg
County building permits.

Run:
    pip install -r requirements.txt
    python src/download_data.py      # creates data/permits.csv
    streamlit run app.py
"""

import os

import pandas as pd
import plotly.express as px
import streamlit as st

DATA = os.path.join(os.path.dirname(__file__), "data", "permits.csv")
UPTOWN_ZIP = "28202"
RESIDENTIAL = "One/Two Family"

st.set_page_config(page_title="Charlotte Development Explorer", layout="wide")


@st.cache_data
def load():
    df = pd.read_csv(DATA, dtype={"zipcode": "string", "permitnum": "string"})
    df["issuedate"] = pd.to_datetime(df["issuedate"], unit="ms", errors="coerce")
    df["year"] = df["issuedate"].dt.year
    for c in ["bldgcost", "numunits", "totalsqft", "xcoord", "ycoord"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["zip5"] = df["zipcode"].str.extract(r"(\d{5})")
    df["ptype"] = df["permittype"].fillna("Other").str.strip().str.title()
    return df[(df.year >= 2000) & (df.year <= 2026)]


if not os.path.exists(DATA):
    st.error("No data found. Run `python src/download_data.py` first to create data/permits.csv.")
    st.stop()

df = load()

st.title("🏗️ Charlotte Development Explorer")
st.caption(
    "Building permits from Mecklenburg County open data. Track where and when "
    "Charlotte is growing — with a focus on Uptown / Center City (ZIP 28202)."
)

# ---- Sidebar filters ----
st.sidebar.header("Filters")
yr = st.sidebar.slider("Year range", 2000, 2026, (2015, 2025))
types = st.sidebar.multiselect(
    "Permit type", sorted(df.ptype.unique()),
    default=[t for t in [RESIDENTIAL, "Commercial"] if t in df.ptype.unique()],
)
uptown_only = st.sidebar.checkbox("Uptown only (ZIP 28202)")

d = df[(df.year >= yr[0]) & (df.year <= yr[1])]
if types:
    d = d[d.ptype.isin(types)]
if uptown_only:
    d = d[d.zip5 == UPTOWN_ZIP]

# ---- KPIs ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("Permits", f"{len(d):,}")
c2.metric("Declared value", f"${d.bldgcost[d.bldgcost > 0].sum()/1e9:,.1f}B")
c3.metric("Homes permitted", f"{int(d.loc[d.ptype==RESIDENTIAL,'numunits'].clip(lower=0).sum()):,}")
share = (len(d[d.zip5 == UPTOWN_ZIP]) / len(d) * 100) if len(d) else 0
c4.metric("Uptown share", f"{share:,.1f}%")

# ---- Charts ----
left, right = st.columns(2)
with left:
    per_year = d.groupby("year").size().reset_index(name="permits")
    st.plotly_chart(
        px.bar(per_year, x="year", y="permits", title="Permits issued per year",
               color_discrete_sequence=["#1f6feb"]),
        use_container_width=True,
    )
with right:
    inv = (d[d.bldgcost > 0].groupby("year")["bldgcost"].sum() / 1e9).reset_index()
    st.plotly_chart(
        px.area(inv, x="year", y="bldgcost", title="Declared construction value ($B)",
                color_discrete_sequence=["#e8590c"]),
        use_container_width=True,
    )

zips = (d[d.bldgcost > 0].groupby("zip5")["bldgcost"].sum() / 1e9).nlargest(12).reset_index()
st.plotly_chart(
    px.bar(zips.sort_values("bldgcost"), x="bldgcost", y="zip5", orientation="h",
           title="Top ZIP codes by declared construction value ($B)",
           color_discrete_sequence=["#2f9e44"]),
    use_container_width=True,
)

# ---- Development footprint (State Plane coords) ----
geo = d[(d.xcoord > 0) & (d.ycoord > 0)].sample(min(20000, len(d[(d.xcoord > 0)])), random_state=1) \
    if len(d[(d.xcoord > 0)]) else d.iloc[0:0]
if len(geo):
    geo = geo.assign(Area=geo.zip5.eq(UPTOWN_ZIP).map({True: "Uptown", False: "Rest of county"}))
    st.plotly_chart(
        px.scatter(geo, x="xcoord", y="ycoord", color="Area", opacity=0.4,
                   title="Development footprint (each point = a permit)",
                   color_discrete_map={"Uptown": "#e8590c", "Rest of county": "#8899aa"}),
        use_container_width=True,
    )

st.caption("Source: Mecklenburg County Building Permits (public ArcGIS Feature Service). Built by Anthony Muttillo.")
