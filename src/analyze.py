"""
Analyze Charlotte / Mecklenburg County building permits.

Reads data/permits.csv (produced by src/download_data.py), cleans the data,
writes figures to figures/, and prints a findings summary to the console.

Run:  python src/analyze.py
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import seaborn as sns

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data", "permits.csv")
FIG = os.path.join(HERE, "..", "figures")
UPTOWN_ZIP = "28202"          # Center City / Uptown Charlotte
RESIDENTIAL = "One/Two Family"  # county's label for single/two-family homes
ACCENT = "#1f6feb"
UPTOWN_COLOR = "#e8590c"

sns.set_theme(style="whitegrid")
plt.rcParams.update({"figure.dpi": 110, "savefig.bbox": "tight", "axes.titleweight": "bold"})


def load():
    df = pd.read_csv(DATA, dtype={"zipcode": "string", "permitnum": "string"})
    df["issuedate"] = pd.to_datetime(df["issuedate"], unit="ms", errors="coerce")
    df["year"] = df["issuedate"].dt.year
    for col in ["bldgcost", "totalsqft", "heatsqft", "numunits", "xcoord", "ycoord"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["zip5"] = df["zipcode"].str.extract(r"(\d{5})")
    df["ptype"] = df["permittype"].fillna("Other").str.strip().str.title()
    return df


def save(fig, name):
    path = os.path.join(FIG, name)
    fig.savefig(path)
    plt.close(fig)
    print(f"  wrote figures/{name}")


def fig_permits_by_year(df):
    d = df[(df.year >= 2000) & (df.year <= 2025)].copy()
    top = d["ptype"].value_counts().nlargest(3).index
    d["grp"] = d["ptype"].where(d["ptype"].isin(top), "Other")
    piv = d.pivot_table(index="year", columns="grp", values="permitnum",
                        aggfunc="count", fill_value=0)
    piv.index = piv.index.astype(int)
    fig, ax = plt.subplots(figsize=(10, 5.2))
    piv.plot(kind="bar", stacked=True, ax=ax, width=0.85,
             colormap="viridis")
    ax.set_title("Charlotte Building Permits Issued per Year (2000–2025)")
    ax.set_xlabel(""); ax.set_ylabel("Permits issued")
    ax.legend(title="Permit type", frameon=False)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    save(fig, "permits_by_year.png")


def fig_investment_by_year(df):
    d = df[(df.year >= 2000) & (df.year <= 2025) & (df.bldgcost > 0)]
    s = d.groupby("year")["bldgcost"].sum() / 1e9
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.fill_between(s.index, s.values, color=ACCENT, alpha=0.25)
    ax.plot(s.index, s.values, color=ACCENT, marker="o", lw=2)
    ax.set_title("Declared Construction Value of Permits per Year")
    ax.set_xlabel(""); ax.set_ylabel("Building cost ($ billions)")
    save(fig, "investment_by_year.png")


def fig_residential_units(df):
    d = df[(df.year >= 2000) & (df.year <= 2025) &
           (df.ptype == RESIDENTIAL) & (df.numunits > 0)]
    s = d.groupby("year")["numunits"].sum()
    s.index = s.index.astype(int)
    fig, ax = plt.subplots(figsize=(10, 5.2))
    sns.barplot(x=s.index, y=s.values, color="#2f9e44", ax=ax)
    ax.set_title("New Single/Two-Family Dwelling Units Permitted per Year")
    ax.set_xlabel(""); ax.set_ylabel("Dwelling units")
    ax.tick_params(axis="x", rotation=90)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    save(fig, "residential_units_by_year.png")


def fig_uptown_investment(df):
    d = df[(df.year >= 2000) & (df.year <= 2025) & (df.bldgcost > 0)]
    up = d[d.zip5 == UPTOWN_ZIP].groupby("year")["bldgcost"].sum() / 1e6
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.bar(up.index, up.values, color=UPTOWN_COLOR)
    ax.set_title(f"Uptown Charlotte (ZIP {UPTOWN_ZIP}) Construction Value per Year")
    ax.set_xlabel(""); ax.set_ylabel("Building cost ($ millions)")
    save(fig, "uptown_investment.png")


def fig_top_zips(df):
    d = df[df.bldgcost > 0]
    top = (d.groupby("zip5")["bldgcost"].sum() / 1e9).nlargest(12).sort_values()
    colors = [UPTOWN_COLOR if z == UPTOWN_ZIP else ACCENT for z in top.index]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(top.index, top.values, color=colors)
    ax.set_title("Top ZIP Codes by Total Declared Construction Value (all years)")
    ax.set_xlabel("Building cost ($ billions)"); ax.set_ylabel("ZIP code")
    ax.text(0.98, 0.05, "Orange = Uptown (28202)", transform=ax.transAxes,
            ha="right", color=UPTOWN_COLOR, fontweight="bold")
    save(fig, "top_zips_by_value.png")


def fig_map(df):
    d = df[(df.xcoord > 0) & (df.ycoord > 0) & (df.year >= 2010)]
    fig, ax = plt.subplots(figsize=(8, 8))
    hb = ax.hexbin(d.xcoord, d.ycoord, gridsize=60, cmap="magma", mincnt=1, bins="log")
    up = d[d.zip5 == UPTOWN_ZIP]
    ax.scatter(up.xcoord.median(), up.ycoord.median(), s=260, facecolors="none",
               edgecolors="#00d4ff", linewidths=2.5, label="Uptown (28202)")
    ax.set_title("Where Charlotte Is Building (permit density, 2010–present)")
    ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
    ax.legend(loc="upper right", frameon=True)
    fig.colorbar(hb, ax=ax, shrink=0.6, label="permits (log scale)")
    save(fig, "development_map.png")


def findings(df):
    valid = df[df.bldgcost > 0]
    total = len(df)
    span = f"{int(df.year.min())}-{int(df.year.max())}"
    invest = valid.bldgcost.sum() / 1e9
    by_year = df[(df.year >= 2000) & (df.year <= 2025)].year.value_counts()
    peak_yr, peak_n = by_year.idxmax(), by_year.max()
    inv_yr = (valid[(valid.year >= 2000) & (valid.year <= 2025)]
              .groupby("year").bldgcost.sum())
    inv_peak_yr = inv_yr.idxmax()
    up = df[df.zip5 == UPTOWN_ZIP]
    up_inv = valid[valid.zip5 == UPTOWN_ZIP].bldgcost.sum() / 1e9
    res_units = df[(df.ptype == RESIDENTIAL) & (df.year >= 2015)].numunits.sum()
    top_zip_val = valid.groupby("zip5").bldgcost.sum().idxmax()

    print("\n================  FINDINGS  ================")
    print(f"Permit records analyzed : {total:,}  ({span})")
    print(f"Total declared value    : ${invest:,.1f}B")
    print(f"Busiest permit year     : {int(peak_yr)}  ({int(peak_n):,} permits)")
    print(f"Peak investment year    : {int(inv_peak_yr)}")
    print(f"Uptown (28202) permits  : {len(up):,}")
    print(f"Uptown declared value   : ${up_inv:,.1f}B")
    print(f"Residential units 2015+ : {int(res_units):,}")
    print(f"Top ZIP by value        : {top_zip_val}")
    print("===========================================\n")


def main():
    os.makedirs(FIG, exist_ok=True)
    df = load()
    print(f"Loaded {len(df):,} permits.")
    fig_permits_by_year(df)
    fig_investment_by_year(df)
    fig_residential_units(df)
    fig_uptown_investment(df)
    fig_top_zips(df)
    fig_map(df)
    findings(df)


if __name__ == "__main__":
    main()
