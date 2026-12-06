"""
Question: Who makes the most electricity per person?
Dataset: Our World in Data, Energy dataset (Ember; Energy Institute)  https://github.com/owid/energy-data
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"energy.csv": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"}
MIN_POP = 1_000_000


def analyze(raw_dir, out_dir):
    e = pd.read_csv(Path(raw_dir) / "energy.csv")
    c = e[e.iso_code.notna() & ~e.iso_code.astype(str).str.startswith("OWID")]
    end = int(c.dropna(subset=["per_capita_electricity"]).year.max())
    z = c[(c.year == end) & (c.population >= MIN_POP) & (c.per_capita_electricity > 0)].dropna(subset=["per_capita_electricity"])
    z = z.sort_values("per_capita_electricity", ascending=False)
    pick = lambda n: float(e[(e.country == n) & (e.year == end)].per_capita_electricity.iloc[0])
    top, bottom = z.head(5), z.tail(3)
    facts = {
        "question": "Who makes the most electricity per person?",
        "source": "Our World in Data, Energy dataset (Ember; Energy Institute Statistical Review)",
        "source_short": "Our World in Data (Ember, Energy Institute)",
        "source_url": "https://github.com/owid/energy-data",
        "data_years": str(end), "filters_short": "generation per person, countries over 1 million people",
        "end_year": end, "n_countries": int(len(z)),
        "top": [{"country": r.country, "kwh": int(round(r.per_capita_electricity))} for r in top.itertuples()],
        "bottom": [{"country": r.country, "kwh": int(round(r.per_capita_electricity))} for r in bottom.itertuples()],
        "us_kwh": int(round(pick("United States"))), "china_kwh": int(round(pick("China"))),
        "india_kwh": int(round(pick("India"))), "world_kwh": int(round(pick("World"))),
        "top_vs_bottom": int(round(top.iloc[0].per_capita_electricity / bottom.iloc[-1].per_capita_electricity)),
        "review_flags": ["Generation: this counts electricity made in each country; some export power and some import it",
                         f"{end}: figures are preliminary estimates and may be revised"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    z[["country", "per_capita_electricity", "electricity_generation", "population"]].rename(columns={
        "country": "Country", "per_capita_electricity": f"Electricity per person {end} (kWh)",
        "electricity_generation": f"Electricity {end} (TWh)", "population": f"Population {end}"}).round(1) \
        .to_csv(out / "data_table.csv", index=False)
    return facts
