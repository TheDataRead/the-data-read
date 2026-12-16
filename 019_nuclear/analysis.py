"""
Question: Which countries rely most on nuclear power?
Dataset: Our World in Data, Energy dataset (Ember; Energy Institute)  https://github.com/owid/energy-data
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"energy.csv": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"}
MIN_TWH = 20


def analyze(raw_dir, out_dir):
    e = pd.read_csv(Path(raw_dir) / "energy.csv")
    c = e[e.iso_code.notna() & ~e.iso_code.astype(str).str.startswith("OWID")]
    end = int(c.dropna(subset=["nuclear_share_elec"]).year.max())
    z = c[(c.year == end) & (c.electricity_generation >= MIN_TWH)].dropna(subset=["nuclear_share_elec"])
    z = z.sort_values("nuclear_share_elec", ascending=False)
    w = e[e.country == "World"].set_index("year")
    peak = int(w.nuclear_share_elec.idxmax())
    pick = lambda n: round(float(e[(e.country == n) & (e.year == end)].nuclear_share_elec.iloc[0]), 1)
    big = z.sort_values("nuclear_electricity", ascending=False).head(3)
    facts = {
        "question": "Which countries rely most on nuclear power?",
        "source": "Our World in Data, Energy dataset (Ember; Energy Institute Statistical Review)",
        "source_short": "Our World in Data (Ember, Energy Institute)",
        "source_url": "https://github.com/owid/energy-data",
        "data_years": f"1985-{end}", "filters_short": f"countries making {MIN_TWH}+ TWh",
        "end_year": end, "min_twh": MIN_TWH,
        "top": [{"country": r.country, "share": round(float(r.nuclear_share_elec), 1)} for r in z.head(5).itertuples()],
        "world_peak_year": peak, "world_peak": round(float(w.loc[peak, "nuclear_share_elec"]), 1),
        "world_end": round(float(w.loc[end, "nuclear_share_elec"]), 1),
        "big": {n: pick(n) for n in ["United States", "China", "Japan", "Germany"]},
        "most_twh": [{"country": r.country, "twh": int(round(r.nuclear_electricity))} for r in big.itertuples()],
        "review_flags": ["Germany: closed its last nuclear plants in 2023, so its share is now 0",
                         f"{end}: figures are preliminary estimates and may be revised"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    z[["country", "nuclear_share_elec", "nuclear_electricity", "electricity_generation"]].rename(columns={
        "country": "Country", "nuclear_share_elec": f"Nuclear share {end} (%)", "nuclear_electricity": f"Nuclear {end} (TWh)",
        "electricity_generation": f"All electricity {end} (TWh)"}).round(1).to_csv(out / "data_table.csv", index=False)
    return facts
