"""
Question: Who emits the most CO2 per person?
Dataset: Our World in Data, CO2 and Greenhouse Gas Emissions (Global Carbon Project)  https://github.com/owid/co2-data
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"co2.csv": "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"}
MIN_POP = 1_000_000


def analyze(raw_dir, out_dir):
    d = pd.read_csv(Path(raw_dir) / "co2.csv")
    c = d[d.iso_code.notna() & ~d.iso_code.astype(str).str.startswith("OWID")]
    end = int(c.dropna(subset=["co2_per_capita"]).year.max())
    e = c[(c.year == end) & (c.population >= MIN_POP)].dropna(subset=["co2_per_capita"])
    e = e.sort_values("co2_per_capita", ascending=False)
    rank = {n: i + 1 for i, n in enumerate(e.country)}
    top = e.head(5)
    pick = lambda n: d[(d.country == n) & (d.year == end)].iloc[0]
    us, cn, ind, w = pick("United States"), pick("China"), pick("India"), pick("World")
    facts = {
        "question": "Who emits the most CO2 per person?",
        "source": "Our World in Data, CO2 dataset (Global Carbon Project)",
        "source_short": "Our World in Data (Global Carbon Project)",
        "source_url": "https://github.com/owid/co2-data",
        "data_years": str(end), "filters_short": "fossil CO2 per person, countries over 1 million people",
        "end_year": end, "n_countries": int(len(e)),
        "top": [{"country": r.country, "t": round(float(r.co2_per_capita), 1)} for r in top.itertuples()],
        "us_t": round(float(us.co2_per_capita), 1), "us_rank": rank["United States"],
        "china_t": round(float(cn.co2_per_capita), 1), "china_rank": rank["China"],
        "india_t": round(float(ind.co2_per_capita), 1), "world_t": round(float(w.co2_per_capita), 1),
        "china_share_total": round(float(cn.share_global_co2)), "qatar_vs_india": round(float(top.iloc[0].co2_per_capita / ind.co2_per_capita)),
        "qatar_total_mt": round(float(top.iloc[0].co2)), "us_hist_share": round(float(us.share_global_cumulative_co2)), "china_total_mt": round(float(cn.co2)),
        "review_flags": [f"{end}: figures are preliminary estimates and may be revised",
                         "Imports: CO2 released making goods abroad is counted where it was made, not where it was bought"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    e[["country", "co2_per_capita", "co2", "population"]].rename(columns={
        "country": "Country", "co2_per_capita": f"CO2 per person {end} (tonnes)", "co2": f"CO2 {end} (million tonnes)",
        "population": f"Population {end}"}).round(2).to_csv(out / "data_table.csv", index=False)
    return facts
