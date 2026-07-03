# Charlotte Development Analysis

**Where and when is Charlotte, NC actually being built?** This project analyzes
**482,252 real building permits** issued across Mecklenburg County from
**1990–2026** to map the city's growth — with a focus on **Uptown / Center City
(ZIP 28202)**, home to Bank of America, Truist, and Wells Fargo.

Data comes straight from the county's public
[Building Permits ArcGIS Feature Service](https://meckgis.mecklenburgcountync.gov/server/rest/services/BuildingPermits/FeatureServer/0)
— pulled reproducibly by a script, not a static download.

---

## Key findings

- **$82.8B** in declared construction value across **482,252** permits.
- Permitting peaked in **2006 (20,738 permits)** during the pre-2008 housing
  boom, collapsed through the **2008–2010** recession, and has since recovered
  to consistently high levels.
- **Declared construction value peaked in 2022** — dollars invested per permit
  are far higher today than during the 2000s volume boom, reflecting larger,
  denser projects.
- **Uptown (ZIP 28202) is the single most valuable ZIP code in the county**,
  with **16,788 permits worth $7.8B** — the densest concentration of
  construction dollars anywhere in Charlotte.
- **152,221 new single/two-family homes** have been permitted since 2015.

---

## Visuals

### Where Charlotte is building
A permit-density map of Mecklenburg County (2010–present). The development
hotspot sits directly over Uptown.

![Development density map](figures/development_map.png)

### Permits issued per year
Single/two-family construction drives volume; the 2006 peak and 2008–2010 crash
are unmistakable.

![Permits by year](figures/permits_by_year.png)

### Declared construction value per year
![Investment by year](figures/investment_by_year.png)

### New single/two-family homes permitted per year
![Residential units by year](figures/residential_units_by_year.png)

### Uptown (28202) construction value per year
![Uptown investment](figures/uptown_investment.png)

### Top ZIP codes by total construction value
![Top ZIPs](figures/top_zips_by_value.png)

---

## Interactive dashboard

An accompanying **Streamlit** app lets you filter by year range, permit type,
and Uptown-only, with live KPIs and charts:

```bash
streamlit run app.py
```

---

## Reproduce it

```bash
git clone https://github.com/AnthonyMutt/charlotte-development-analysis.git
cd charlotte-development-analysis
pip install -r requirements.txt

python src/download_data.py   # pulls ~482K permits -> data/permits.csv (~97 MB)
python src/analyze.py         # writes figures/ and prints the findings above
streamlit run app.py          # optional interactive dashboard
```

The raw data is re-downloadable and therefore git-ignored; the generated
figures are committed so the results are visible without running anything.

## Tech stack

`Python` · `pandas` · `matplotlib` · `seaborn` · `requests` · `Streamlit` · `Plotly`

## Notes & caveats

- **Building cost** is the *declared construction value* on the permit, not a
  sale price or market value; it is a consistent proxy for investment, not an
  appraisal.
- Multi-family housing (apartments) is generally permitted under the
  **Commercial** type, so the single/two-family figure understates total new
  housing units.
- 2026 is a partial year; annual charts run through 2025.

## License

[MIT](LICENSE) — data © Mecklenburg County, used under its open-data terms.
