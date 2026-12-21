"""
Question: Which countries get the most electricity from solar?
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
    end = int(c.dropna(subset=["solar_share_elec"]).year.max())
    z = c[(c.year == end) & (c.electricity_generation >= MIN_TWH)].dropna(subset=["solar_share_elec"])
    z = z.sort_values("solar_share_elec", ascending=False)
    w = e[e.country == "World"].set_index("year")
    r1 = lambda v: round(float(v), 1)
    pick = lambda n: r1(c[(c.country == n) & (c.year == end)].solar_share_elec.iloc[0])
    cn = float(c[(c.country == "China") & (c.year == end)].solar_electricity.iloc[0])
    facts = {
        "question": "Which countries get the most electricity from solar?",
        "source": "Our World in Data, Energy dataset (Ember; Energy Institute Statistical Review)",
        "source_short": "Our World in Data (Ember, Energy Institute)",
        "source_url": "https://github.com/owid/energy-data",
        "data_years": f"2015-{end}", "filters_short": f"countries making {MIN_TWH}+ TWh",
        "end_year": end, "min_twh": MIN_TWH,
        "top": [{"country": r.country, "share": r1(r.solar_share_elec)} for r in z.head(5).itertuples()],
        "big": {n: pick(n) for n in ["United States", "China", "India", "Germany"]},
        "world_2015": r1(w.loc[2015, "solar_share_elec"]), "world_end": r1(w.loc[end, "solar_share_elec"]),
        "world_x": round(float(w.loc[end, "solar_electricity"] / w.loc[2015, "solar_electricity"])),
        "china_twh": round(cn), "china_share_of_world": round(cn / float(w.loc[end, "solar_electricity"]) * 100),
        "review_flags": [f"{end}: figures are preliminary estimates and may be revised"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    z[["country", "solar_share_elec", "solar_electricity"]].rename(columns={"country": "Country",
        "solar_share_elec": f"Solar share {end} (%)", "solar_electricity": f"Solar {end} (TWh)"}).round(1).to_csv(out / "data_table.csv", index=False)
    return facts
