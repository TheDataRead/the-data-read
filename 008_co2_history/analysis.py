"""
Question: Who put the most CO2 in the air since 1750?
Dataset: Our World in Data, CO2 and Greenhouse Gas Emissions (Global Carbon Project)  https://github.com/owid/co2-data
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"co2.csv": "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"}


def analyze(raw_dir, out_dir):
    d = pd.read_csv(Path(raw_dir) / "co2.csv")
    c = d[d.iso_code.notna() & ~d.iso_code.astype(str).str.startswith("OWID")]
    end = int(c.dropna(subset=["share_global_cumulative_co2"]).year.max())
    e = c[c.year == end].dropna(subset=["share_global_cumulative_co2"]).sort_values("share_global_cumulative_co2", ascending=False)
    top = e.head(6)
    w = d[d.country == "World"].set_index("year")
    first = int(w.dropna(subset=["co2"]).index.min())
    half_year = int(w[w.cumulative_co2 >= w.loc[end, "cumulative_co2"] / 2].index.min())
    eu = ["Germany", "United Kingdom", "France", "Italy", "Poland", "Spain", "Netherlands", "Belgium"]
    facts = {
        "question": "Who put the most CO2 in the air since 1750?",
        "source": "Our World in Data, CO2 dataset (Global Carbon Project)",
        "source_short": "Our World in Data (Global Carbon Project)",
        "source_url": "https://github.com/owid/co2-data",
        "data_years": f"{first}-{end}", "filters_short": "fossil CO2, cumulative",
        "first_year": first, "end_year": end,
        "top": [{"country": r.country, "hist": round(float(r.share_global_cumulative_co2), 1),
                 "now": round(float(r.share_global_co2), 1)} for r in top.itertuples()],
        "half_since": half_year, "years_since_half": end - half_year,
        "total_bn_t": round(float(w.loc[end, "cumulative_co2"]) / 1000),
        "review_flags": [f"{end}: figures are preliminary estimates and may be revised",
                         "Borders: countries are counted by today's borders, so the USSR is split among its successors"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    e[["country", "share_global_cumulative_co2", "share_global_co2", "cumulative_co2"]].rename(columns={
        "country": "Country", "share_global_cumulative_co2": f"Share of all CO2 {first}-{end} (%)",
        "share_global_co2": f"Share of CO2 in {end} (%)", "cumulative_co2": "Cumulative CO2 (million tonnes)"}) \
        .round(2).to_csv(out / "data_table.csv", index=False)
    return facts
